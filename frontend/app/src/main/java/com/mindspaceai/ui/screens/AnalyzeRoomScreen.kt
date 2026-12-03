package com.mindspaceai.ui.screens

import android.app.Activity
import android.content.ClipData
import android.content.Intent
import android.net.Uri
import android.provider.MediaStore
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.core.content.FileProvider
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.network.DeviceCreateRequest
import com.mindspaceai.network.DetectedRoomDevice
import com.mindspaceai.repository.MindSpaceRepository
import com.mindspaceai.ui.components.CardBox
import com.mindspaceai.ui.components.Eyebrow
import com.mindspaceai.ui.components.PrimaryButton
import com.mindspaceai.ui.components.ScreenScaffold
import com.mindspaceai.ui.components.StatusPill
import com.mindspaceai.ui.theme.*
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.io.File

private data class RoomDeviceDraft(
    val deviceType: String,
    val name: String,
    val confidence: Double? = null,
    val frameSightings: Int = 0,
    val selected: Boolean = true,
)

@Composable
fun AnalyzeRoomScreen(
    repository: MindSpaceRepository,
    roomId: String,
    roomName: String,
    onBack: () -> Unit,
    onDevicesAdded: () -> Unit,
) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var displayedRoomName by remember(roomId, roomName) { mutableStateOf(roomName) }
    var renameDialogOpen by remember { mutableStateOf(false) }
    var roomNameDraft by remember { mutableStateOf(roomName) }
    var drafts by remember { mutableStateOf<List<RoomDeviceDraft>>(emptyList()) }
    var error by remember { mutableStateOf<String?>(null) }
    var notice by remember { mutableStateOf<String?>(null) }
    var busy by remember { mutableStateOf(false) }
    var sampledFrameCount by remember { mutableIntStateOf(0) }
    var videoLengthSeconds by remember { mutableDoubleStateOf(0.0) }
    var manualName by remember { mutableStateOf("") }
    var manualType by remember { mutableStateOf("") }
    var cameraVideoFile by remember { mutableStateOf<File?>(null) }

    suspend fun analyzeFile(file: File) {
        busy = true
        error = null
        notice = null
        try {
            val result = repository.analyzeRoomVideo(file, roomId)
            sampledFrameCount = result.sampledFrames
            videoLengthSeconds = result.durationSeconds
            drafts = result.detectedDevices.map { it.toDraft() }
            if (drafts.isEmpty()) notice = "No supported devices were confidently detected. You can add devices manually below."
        } catch (exception: Exception) {
            error = exception.message ?: "Unable to analyze this video."
        } finally {
            file.delete()
            busy = false
        }
    }

    val videoPicker = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { uri ->
        if (uri != null) {
            scope.launch {
                busy = true
                error = null
                try {
                    val copiedFile = withContext(Dispatchers.IO) { copyVideoToCache(context, uri) }
                    analyzeFile(copiedFile)
                } catch (exception: Exception) {
                    error = exception.message ?: "Could not read the selected video."
                    busy = false
                }
            }
        }
    }

    val cameraLauncher = rememberLauncherForActivityResult(ActivityResultContracts.StartActivityForResult()) { result ->
        val file = cameraVideoFile
        cameraVideoFile = null
        if (result.resultCode == Activity.RESULT_OK && file != null && file.length() > 0L) {
            scope.launch { analyzeFile(file) }
        } else {
            file?.delete()
            if (result.resultCode == Activity.RESULT_OK) error = "The camera did not return a usable video."
        }
    }

    ScreenScaffold("Analyze your room", onBack) {
        CardBox {
            Eyebrow("Room setup")
            Spacer(Modifier.height(6.dp))
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(
                    displayedRoomName,
                    color = MindSpaceTextSecondary,
                    fontSize = 13.sp,
                    fontWeight = FontWeight.Medium,
                    modifier = Modifier.weight(1f),
                )
                TextButton(onClick = {
                    roomNameDraft = displayedRoomName
                    renameDialogOpen = true
                }) { Text("Edit name") }
            }
            Spacer(Modifier.height(6.dp))
            Text("Scan a walkthrough video", color = MindSpaceText, fontSize = 19.sp, fontWeight = FontWeight.SemiBold)
            Spacer(Modifier.height(6.dp))
            Text(
                "We’ll suggest visible devices for this room. Review the list before anything is added. The video is processed temporarily and is not saved to your Twin.",
                color = MindSpaceTextSecondary, fontSize = 12.sp, lineHeight = 18.sp,
            )
            Spacer(Modifier.height(14.dp))
            Button(
                enabled = !busy,
                onClick = {
                    val directory = File(context.cacheDir, "room_videos").apply { mkdirs() }
                    val output = File.createTempFile("walkthrough_", ".mp4", directory)
                    val uri = FileProvider.getUriForFile(context, "${context.packageName}.fileprovider", output)
                    cameraVideoFile = output
                    val captureIntent = Intent(MediaStore.ACTION_VIDEO_CAPTURE).apply {
                        putExtra(MediaStore.EXTRA_OUTPUT, uri)
                        putExtra(MediaStore.EXTRA_DURATION_LIMIT, 120)
                        putExtra(MediaStore.EXTRA_SIZE_LIMIT, 100L * 1024 * 1024)
                        clipData = ClipData.newRawUri("Room walkthrough", uri)
                        addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_GRANT_WRITE_URI_PERMISSION)
                    }
                    if (captureIntent.resolveActivity(context.packageManager) == null) {
                        output.delete()
                        cameraVideoFile = null
                        error = "No camera app is available to record a video. Choose an existing video instead."
                    } else {
                        cameraLauncher.launch(captureIntent)
                    }
                },
            ) { Text("Record walkthrough") }
            Spacer(Modifier.height(8.dp))
            OutlinedButton(
                enabled = !busy,
                onClick = {
                    videoPicker.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.VideoOnly))
                },
            ) { Text("Choose existing video") }
            if (busy) {
                Spacer(Modifier.height(14.dp))
                LinearProgressIndicator(Modifier.fillMaxWidth())
                Spacer(Modifier.height(6.dp))
                Text(
                    "Uploading and scanning video. The first scan may take several minutes while the model initializes.",
                    color = MindSpaceTextSecondary,
                    fontSize = 12.sp,
                    lineHeight = 18.sp,
                )
            }
        }

        error?.let { Text(it, color = MindSpaceWarning, fontSize = 12.sp, modifier = Modifier.padding(top = 10.dp)) }
        notice?.let { Text(it, color = MindSpaceTextSecondary, fontSize = 12.sp, modifier = Modifier.padding(top = 10.dp)) }

        if (sampledFrameCount > 0) {
            Spacer(Modifier.height(12.dp))
            CardBox {
                Eyebrow("Review suggestions")
                Spacer(Modifier.height(5.dp))
                Text("${drafts.count { it.selected }} selected · ${videoLengthSeconds.toInt()} sec video · $sampledFrameCount frames checked", color = MindSpaceTextSecondary, fontSize = 12.sp)
                Spacer(Modifier.height(8.dp))
                drafts.forEachIndexed { index, draft ->
                    if (index > 0) HorizontalDivider(color = MindSpaceOutline)
                    Row(
                        modifier = Modifier.fillMaxWidth().padding(vertical = 8.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Checkbox(
                            checked = draft.selected,
                            onCheckedChange = { checked -> drafts = drafts.replaceAt(index) { it.copy(selected = checked) } },
                        )
                        Column(Modifier.weight(1f)) {
                            OutlinedTextField(
                                value = draft.name,
                                onValueChange = { name -> drafts = drafts.replaceAt(index) { it.copy(name = name.take(60)) } },
                                label = { Text("Device name") },
                                singleLine = true,
                            )
                            Text("${draft.deviceType.replace('_', ' ')} · ${(draft.confidence ?: 0.0).times(100).toInt()}% confidence · seen in ${draft.frameSightings} frames", color = MindSpaceTextSecondary, fontSize = 10.sp)
                        }
                        TextButton(onClick = { drafts = drafts.filterIndexed { i, _ -> i != index } }) {
                            Text("Remove", color = MindSpaceWarning)
                        }
                    }
                }
            }
        }

        Spacer(Modifier.height(12.dp))
        CardBox {
            Eyebrow("Add a missed device")
            Spacer(Modifier.height(5.dp))
            OutlinedTextField(
                value = manualName,
                onValueChange = { manualName = it.take(60) },
                label = { Text("Device name") },
                singleLine = true,
                modifier = Modifier.fillMaxWidth(),
            )
            OutlinedTextField(
                value = manualType,
                onValueChange = { manualType = it.take(40) },
                label = { Text("Device type") },
                singleLine = true,
                modifier = Modifier.fillMaxWidth(),
            )
            Spacer(Modifier.height(8.dp))
            OutlinedButton(
                enabled = !busy && manualName.isNotBlank() && manualType.isNotBlank(),
                onClick = {
                    drafts = drafts + RoomDeviceDraft(
                        deviceType = manualType.trim().lowercase().replace(Regex("[^a-z0-9]+"), "_"),
                        name = manualName.trim(),
                    )
                    manualName = ""
                    manualType = ""
                },
            ) { Text("Add to review list") }
        }

        Spacer(Modifier.height(14.dp))
        PrimaryButton(
            text = if (busy) "Working…" else "Add selected devices to this room",
            onClick = {
                val selected = drafts.filter { it.selected && it.name.isNotBlank() && it.deviceType.isNotBlank() }
                scope.launch {
                    busy = true
                    error = null
                    try {
                        val result = repository.importRoomDevices(selected.map {
                            DeviceCreateRequest(deviceType = it.deviceType, name = it.name.trim())
                        }, roomId)
                        notice = "Added ${result.importedCount} devices. Review this room’s intent mappings before controlling the new devices with EEG."
                        drafts = emptyList()
                        sampledFrameCount = 0
                    } catch (exception: Exception) {
                        error = exception.message ?: "Unable to add the selected devices."
                    } finally {
                        busy = false
                    }
                }
            },
            modifier = Modifier.fillMaxWidth(),
            enabled = !busy && drafts.any { it.selected && it.name.isNotBlank() && it.deviceType.isNotBlank() },
        )
        if (notice?.startsWith("Added ") == true) {
            Spacer(Modifier.height(8.dp))
            TextButton(onClick = onDevicesAdded) { Text("Return to Digital Twin") }
        }
    }

    if (renameDialogOpen) AlertDialog(
        onDismissRequest = { renameDialogOpen = false },
        title = { Text("Rename room") },
        text = {
            OutlinedTextField(
                value = roomNameDraft,
                onValueChange = { roomNameDraft = it.take(80) },
                label = { Text("Room name") },
                singleLine = true,
            )
        },
        confirmButton = { TextButton(enabled = roomNameDraft.isNotBlank(), onClick = {
            scope.launch {
                runCatching {
                    repository.renameVirtualRoom(roomId, roomNameDraft.trim())
                    displayedRoomName = roomNameDraft.trim()
                }.onFailure { error = it.message ?: "Unable to rename room." }
                renameDialogOpen = false
            }
        }) { Text("Save") } },
        dismissButton = { TextButton(onClick = { renameDialogOpen = false }) { Text("Cancel") } },
    )
}

private fun DetectedRoomDevice.toDraft() = RoomDeviceDraft(
    deviceType = deviceType,
    name = label,
    confidence = confidence,
    frameSightings = frameSightings,
)

private fun List<RoomDeviceDraft>.replaceAt(index: Int, update: (RoomDeviceDraft) -> RoomDeviceDraft) =
    mapIndexed { current, item -> if (current == index) update(item) else item }

private fun copyVideoToCache(context: android.content.Context, uri: Uri): File {
    val resolver = context.contentResolver
    val mime = resolver.getType(uri).orEmpty().lowercase()
    val extension = when (mime) {
        "video/quicktime" -> ".mov"
        "video/x-matroska" -> ".mkv"
        "video/webm" -> ".webm"
        "video/x-msvideo" -> ".avi"
        else -> ".mp4"
    }
    val directory = File(context.cacheDir, "room_videos").apply { mkdirs() }
    val output = File.createTempFile("selected_room_", extension, directory)
    try {
        val input = resolver.openInputStream(uri) ?: error("The selected video could not be opened.")
        input.use { source ->
            output.outputStream().use { sink ->
                val buffer = ByteArray(64 * 1024)
                var total = 0L
                while (true) {
                    val read = source.read(buffer)
                    if (read < 0) break
                    total += read
                    if (total > 100L * 1024 * 1024) error("Room video must be 100 MiB or smaller.")
                    sink.write(buffer, 0, read)
                }
            }
        }
        if (output.length() == 0L) error("The selected video is empty.")
        return output
    } catch (exception: Exception) {
        output.delete()
        throw exception
    }
}
