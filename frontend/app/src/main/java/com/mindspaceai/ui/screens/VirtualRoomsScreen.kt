package com.mindspaceai.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.network.VirtualRoomSummary
import com.mindspaceai.repository.MindSpaceRepository
import com.mindspaceai.ui.components.CardBox
import com.mindspaceai.ui.components.Eyebrow
import com.mindspaceai.ui.components.PrimaryButton
import com.mindspaceai.ui.components.ScreenScaffold
import com.mindspaceai.ui.components.StatusPill
import com.mindspaceai.ui.theme.*
import kotlinx.coroutines.launch

@Composable
fun VirtualRoomsScreen(
    repository: MindSpaceRepository,
    digitalTwins: Boolean,
    onBack: () -> Unit,
    onOpenRoom: (String) -> Unit,
    onAnalyzeRoom: (VirtualRoomSummary) -> Unit,
) {
    var rooms by remember { mutableStateOf<List<VirtualRoomSummary>>(emptyList()) }
    var error by remember { mutableStateOf<String?>(null) }
    var loading by remember { mutableStateOf(true) }
    var creating by remember { mutableStateOf(false) }
    var roomName by remember { mutableStateOf("") }
    var renamingRoom by remember { mutableStateOf<VirtualRoomSummary?>(null) }
    var renameValue by remember { mutableStateOf("") }
    var deleting by remember { mutableStateOf<VirtualRoomSummary?>(null) }
    var creatingScanRoom by remember { mutableStateOf(false) }
    var openingRoom by remember { mutableStateOf(false) }
    val scope = rememberCoroutineScope()

    suspend fun refresh() {
        rooms = if (digitalTwins) repository.getDigitalTwins() else repository.getVirtualRooms()
    }
    LaunchedEffect(digitalTwins) {
        runCatching { refresh() }.onFailure { error = it.message ?: "Unable to load rooms." }
        loading = false
    }

    ScreenScaffold(
        title = if (digitalTwins) "Digital Twins" else "Virtual Rooms",
        onBack = onBack,
        bottomBar = if (digitalTwins && rooms.isNotEmpty() && !loading) {
            {
                PrimaryButton(
                    text = if (creatingScanRoom) "Creating room..." else "Analyze a new room",
                    enabled = !creatingScanRoom,
                    onClick = {
                        scope.launch {
                            creatingScanRoom = true
                            error = null
                            runCatching {
                                val existingNames = rooms.map { it.name.trim().lowercase() }.toSet()
                                var nextNumber = 1
                                while ("scanned room $nextNumber" in existingNames) nextNumber++
                                val newRoom = repository.createVirtualRoom("Scanned Room $nextNumber")
                                repository.saveActiveRoom(newRoom.roomId)
                                onAnalyzeRoom(newRoom)
                            }.onFailure {
                                error = it.message ?: "Unable to create a new room for scanning."
                            }
                            creatingScanRoom = false
                        }
                    },
                    modifier = Modifier.fillMaxWidth(),
                )
            }
        } else null,
    ) {
        CardBox {
            Eyebrow(if (digitalTwins) "One twin per room" else "Your environments")
            Spacer(Modifier.height(5.dp))
            Text(
                if (digitalTwins) "Each room has its own saved digital state." else "Create separate rooms and configure devices and intent mappings in each one.",
                color = MindSpaceTextSecondary, fontSize = 13.sp, lineHeight = 19.sp,
            )
            if (!digitalTwins) {
                Spacer(Modifier.height(14.dp))
                Button(onClick = { roomName = ""; creating = true }) { Text("Create a room") }
            }
        }
        Spacer(Modifier.height(12.dp))
        when {
            loading -> Text("Loading rooms…", color = MindSpaceTextSecondary, modifier = Modifier.padding(12.dp))
            rooms.isEmpty() -> CardBox { Text("No rooms yet. Create a Virtual Room to get started.", color = MindSpaceTextSecondary) }
            else -> rooms.forEach { room ->
                CardBox {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Column(Modifier.weight(1f)) {
                            Text(room.name, color = MindSpaceText, fontSize = 17.sp, fontWeight = FontWeight.SemiBold)
                            Spacer(Modifier.height(5.dp))
                            Text("${room.deviceCount} devices  ·  version ${room.version}", color = MindSpaceTextSecondary, fontSize = 12.sp)
                        }
                        StatusPill("Synced")
                    }
                    Spacer(Modifier.height(10.dp))
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Button(
                            enabled = !openingRoom,
                            onClick = {
                                if (digitalTwins) {
                                    repository.saveActiveRoom(room.roomId)
                                    onOpenRoom(room.roomId)
                                } else {
                                    scope.launch {
                                        openingRoom = true
                                        error = null
                                        try {
                                            // Clear stale selection left by an app shutdown before entering the room.
                                            repository.clearVirtualEnvironmentSelection(room.roomId)
                                            repository.saveActiveRoom(room.roomId)
                                            onOpenRoom(room.roomId)
                                        } catch (exception: Exception) {
                                            error = exception.message ?: "Unable to open the room. Try again."
                                        } finally {
                                            openingRoom = false
                                        }
                                    }
                                }
                            },
                        ) { Text(if (openingRoom && !digitalTwins) "Opening..." else if (digitalTwins) "Open Digital Twin" else "Open room") }
                        TextButton(onClick = {
                            renameValue = room.name
                            renamingRoom = room
                        }) { Text("Rename") }
                        if (!digitalTwins && room.roomId != "room_default") {
                            TextButton(onClick = { deleting = room }) { Text("Delete", color = MindSpaceWarning) }
                        }
                    }
                }
                Spacer(Modifier.height(10.dp))
            }
        }
        if (error != null) Text(error.orEmpty(), color = MindSpaceWarning, modifier = Modifier.padding(8.dp))
    }

    if (creating) AlertDialog(
        onDismissRequest = { creating = false },
        title = { Text("Create Virtual Room") },
        text = { OutlinedTextField(value = roomName, onValueChange = { roomName = it }, label = { Text("Room name") }, singleLine = true) },
        confirmButton = {
            TextButton(enabled = roomName.isNotBlank(), onClick = {
                scope.launch {
                    runCatching { repository.createVirtualRoom(roomName.trim()); refresh() }
                        .onFailure { error = it.message ?: "Unable to create room." }
                    creating = false
                }
            }) { Text("Create") }
        },
        dismissButton = { TextButton(onClick = { creating = false }) { Text("Cancel") } },
    )
    renamingRoom?.let { room -> AlertDialog(
        onDismissRequest = { renamingRoom = null },
        title = { Text("Rename room") },
        text = {
            OutlinedTextField(
                value = renameValue,
                onValueChange = { renameValue = it.take(80) },
                label = { Text("Room name") },
                singleLine = true,
            )
        },
        confirmButton = { TextButton(enabled = renameValue.isNotBlank(), onClick = {
            scope.launch {
                runCatching {
                    repository.renameVirtualRoom(room.roomId, renameValue.trim())
                    refresh()
                }.onFailure { error = it.message ?: "Unable to rename room." }
                renamingRoom = null
            }
        }) { Text("Save") } },
        dismissButton = { TextButton(onClick = { renamingRoom = null }) { Text("Cancel") } },
    ) }
    deleting?.let { room -> AlertDialog(
        onDismissRequest = { deleting = null },
        title = { Text("Delete ${room.name}?") },
        text = { Text("Its room devices and Twin state will be removed from the account.") },
        confirmButton = { TextButton(onClick = {
            scope.launch {
                runCatching {
                    repository.deleteVirtualRoom(room.roomId)
                    if (repository.activeRoomId() == room.roomId) repository.saveActiveRoom("room_default")
                    refresh()
                }
                    .onFailure { error = it.message ?: "Unable to delete room." }
                deleting = null
            }
        }) { Text("Delete", color = MindSpaceWarning) } },
        dismissButton = { TextButton(onClick = { deleting = null }) { Text("Cancel") } },
    ) }
}
