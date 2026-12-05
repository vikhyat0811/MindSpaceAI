package com.mindspaceai.ui.screens

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.Canvas
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.Alignment
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.geometry.Offset
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.network.VirtualEnvironmentState
import com.mindspaceai.network.VirtualObject
import com.mindspaceai.network.IntentWorkflowMapping
import com.mindspaceai.network.DevicePropertyDefinition
import com.mindspaceai.repository.MindSpaceRepository
import com.mindspaceai.ui.components.CardBox
import com.mindspaceai.ui.components.Eyebrow
import com.mindspaceai.ui.components.ScreenScaffold
import com.mindspaceai.ui.components.StatusPill
import com.mindspaceai.ui.theme.*
import kotlinx.coroutines.launch

@Composable
fun VirtualEnvironmentScreen(
    repository: MindSpaceRepository,
    onBack: () -> Unit,
    onUploadEEG: () -> Unit,
) {
    var environment by remember { mutableStateOf<VirtualEnvironmentState?>(null) }
    var message by remember { mutableStateOf<String?>(null) }
    var error by remember { mutableStateOf<String?>(null) }
    var loading by remember { mutableStateOf(true) }
    var executing by remember { mutableStateOf(false) }
    var leavingRoom by remember { mutableStateOf(false) }
    var pendingAction by remember { mutableStateOf<Pair<String, VirtualObject>?>(null) }
    var pendingPropertyChange by remember { mutableStateOf<PendingPropertyChange?>(null) }
    var pendingRemoval by remember { mutableStateOf<VirtualObject?>(null) }
    var deviceName by remember { mutableStateOf("") }
    var deviceType by remember { mutableStateOf("") }
    var additionalStateDrafts by remember { mutableStateOf(listOf<DeviceStateDraft>()) }
    var addingDevice by remember { mutableStateOf(false) }
    var savingMappings by remember { mutableStateOf(false) }
    var workflowMapping by remember { mutableStateOf(IntentWorkflowMapping()) }
    var selectionPatterns by remember { mutableStateOf<Map<String, String>>(emptyMap()) }
    var taskPatterns by remember { mutableStateOf<Map<String, Map<String, String>>>(emptyMap()) }
    var removePattern by remember { mutableStateOf("RIGHT+RIGHT") }
    val scope = rememberCoroutineScope()

    suspend fun refreshEnvironment() {
        environment = repository.getVirtualEnvironment()
    }

    LaunchedEffect(Unit) {
        try {
            refreshEnvironment()
            workflowMapping = repository.getIntentWorkflowMapping()
            removePattern = workflowMapping.removeSequence
            selectionPatterns = environment?.objects?.keys?.associateWith { id ->
                workflowMapping.deviceSelection.entries.firstOrNull { it.value == id }?.key.orEmpty()
            }.orEmpty()
            taskPatterns = environment?.objects?.keys?.associateWith { id ->
                workflowMapping.deviceActions[id].orEmpty()
            }.orEmpty()
        } catch (exception: Exception) {
            error = exception.message ?: "Unable to load the Virtual Environment."
        } finally {
            loading = false
        }
    }

    val closeRoom: () -> Unit = {
        if (!leavingRoom) {
            leavingRoom = true
            scope.launch {
                try {
                    repository.clearVirtualEnvironmentSelection()
                    repository.saveActiveRoom(null)
                    onBack()
                } catch (exception: Exception) {
                    error = exception.message ?: "Unable to close the room and clear its selected device. Try again."
                    leavingRoom = false
                }
            }
        }
    }

    BackHandler(enabled = !leavingRoom, onBack = closeRoom)

    ScreenScaffold(environment?.name ?: "Virtual Environment", closeRoom) {
        Column(
            Modifier
                .fillMaxWidth()
                .padding(bottom = 20.dp),
        ) {
            CardBox {
                Eyebrow("Software simulator")
                Spacer(Modifier.height(5.dp))
                Text("Your virtual room", color = MindSpaceText, fontSize = 19.sp, fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold)
                Spacer(Modifier.height(6.dp))
                Text(
                    "Software-only environment. Confirmed changes are saved to the Digital Twin.",
                    color = MindSpaceTextSecondary,
                    fontSize = 12.sp,
                )
                Spacer(Modifier.height(10.dp))
                StatusPill(
                    when {
                        environment != null -> "Environment synced"
                        loading -> "Loading…"
                        else -> "Unavailable"
                    },
                    environment != null,
                )
                Spacer(Modifier.height(12.dp))
                Button(onClick = onUploadEEG, enabled = !loading && !leavingRoom && environment != null) {
                    Text("Upload EEG recording")
                }
            }

            Spacer(Modifier.height(12.dp))
            CardBox {
                Eyebrow("Room inventory")
                Spacer(Modifier.height(5.dp))
                Text("Add a device", color = MindSpaceText, fontSize = 17.sp, fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold)
                Spacer(Modifier.height(6.dp))
                Text(
                    "Every device starts with ON/OFF. Add optional settings such as speed, temperature, or mode with their allowed values.",
                    color = MindSpaceTextSecondary,
                    fontSize = 12.sp,
                )
                Spacer(Modifier.height(8.dp))
                OutlinedTextField(
                    value = deviceName,
                    onValueChange = { deviceName = it.take(60) },
                    label = { Text("Device name (for example, Bedroom AC)") },
                    singleLine = true,
                    shape = MaterialTheme.shapes.medium,
                    modifier = Modifier.fillMaxWidth(),
                )
                OutlinedTextField(
                    value = deviceType,
                    onValueChange = { deviceType = it.take(40) },
                    label = { Text("Device type (for example, air conditioner)") },
                    singleLine = true,
                    shape = MaterialTheme.shapes.medium,
                    modifier = Modifier.fillMaxWidth(),
                )
                Spacer(Modifier.height(8.dp))
                Text("Additional device settings", color = MindSpaceText, fontSize = 14.sp, fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold)
                Text("Optional. Example: Speed with values 1, 2, 3 and initial value 1.", color = MindSpaceTextSecondary, fontSize = 12.sp)
                additionalStateDrafts.forEachIndexed { index, draft ->
                    Spacer(Modifier.height(6.dp))
                    OutlinedTextField(
                        value = draft.name,
                        onValueChange = { value -> additionalStateDrafts = additionalStateDrafts.toMutableList().also { it[index] = draft.copy(name = value.take(40)) } },
                        label = { Text("Setting name (for example, Speed)") },
                        singleLine = true,
                        modifier = Modifier.fillMaxWidth(),
                    )
                    OutlinedTextField(
                        value = draft.options,
                        onValueChange = { value -> additionalStateDrafts = additionalStateDrafts.toMutableList().also { it[index] = draft.copy(options = value.take(240)) } },
                        label = { Text("Allowed values, comma-separated") },
                        singleLine = true,
                        modifier = Modifier.fillMaxWidth(),
                    )
                    OutlinedTextField(
                        value = draft.initialValue,
                        onValueChange = { value -> additionalStateDrafts = additionalStateDrafts.toMutableList().also { it[index] = draft.copy(initialValue = value.take(40)) } },
                        label = { Text("Initial value (must match one option)") },
                        singleLine = true,
                        modifier = Modifier.fillMaxWidth(),
                    )
                    TextButton(onClick = { additionalStateDrafts = additionalStateDrafts.filterIndexed { draftIndex, _ -> draftIndex != index } }) {
                        Text("Remove setting")
                    }
                }
                TextButton(onClick = { additionalStateDrafts = additionalStateDrafts + DeviceStateDraft() }) {
                    Text("Add a setting")
                }
                Spacer(Modifier.height(8.dp))
                Button(
                    enabled = !addingDevice && deviceName.isNotBlank() && deviceType.isNotBlank(),
                    onClick = {
                        scope.launch {
                            addingDevice = true
                            error = null
                            try {
                                val extraStates = parseDeviceStateDrafts(additionalStateDrafts)
                                val added = repository.addVirtualDevice(deviceType, deviceName, extraStates)
                                refreshEnvironment()
                                workflowMapping = repository.getIntentWorkflowMapping()
                                selectionPatterns = environment?.objects?.keys?.associateWith { id ->
                                    workflowMapping.deviceSelection.entries.firstOrNull { it.value == id }?.key.orEmpty()
                                }.orEmpty()
                                taskPatterns = environment?.objects?.keys?.associateWith { id ->
                                    workflowMapping.deviceActions[id].orEmpty()
                                }.orEmpty()
                                deviceName = ""
                                deviceType = ""
                                additionalStateDrafts = emptyList()
                                message = "${added.name} added. Save intent mappings to include it in EEG control."
                            } catch (exception: Exception) {
                                error = exception.message ?: "Unable to add this device."
                            } finally {
                                addingDevice = false
                            }
                        }
                    },
                ) { Text(if (addingDevice) "Adding..." else "Add device") }
            }

            Spacer(Modifier.height(12.dp))
            environment?.let { current ->
                Eyebrow("Current environment")
                Text(current.name, color = MindSpaceText, fontSize = 17.sp, fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold)
                Text(
                    current.selectedDeviceId?.let { selectedId ->
                        "Opted device: ${current.objects[selectedId]?.name ?: selectedId}"
                    } ?: "No device is currently selected by an EEG sequence.",
                    color = MindSpaceTextSecondary,
                    fontSize = 12.sp,
                )
                Spacer(Modifier.height(8.dp))
                RoomPlan(current.objects.values.toList())
                Spacer(Modifier.height(12.dp))
                current.objects.values.forEach { obj ->
                    VirtualObjectCard(
                        obj = obj,
                        enabled = !executing,
                        onAction = { action -> pendingAction = action to obj },
                        onSetProperty = { propertyName, propertyValue ->
                            pendingPropertyChange = PendingPropertyChange(obj, propertyName, propertyValue)
                        },
                        onRemove = { pendingRemoval = obj },
                    )
                    Spacer(Modifier.height(10.dp))
                }

                Spacer(Modifier.height(10.dp))
                CardBox {
                    Eyebrow("Control setup")
                    Spacer(Modifier.height(5.dp))
                    Text("Intent sequence mappings", color = MindSpaceText, fontSize = 17.sp, fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold)
                    Spacer(Modifier.height(6.dp))
                    Text("Use patterns such as LEFT, RIGHT, LEFT+RIGHT. Device selection, task actions, and removal are handled in separate workflow stages.", color = MindSpaceTextSecondary, fontSize = 12.sp)
                    Spacer(Modifier.height(8.dp))
                    Button(
                        enabled = !savingMappings,
                        onClick = {
                            scope.launch {
                                savingMappings = true
                                error = null
                                try {
                                    workflowMapping = repository.autoMapIntentWorkflow()
                                    removePattern = workflowMapping.removeSequence
                                    selectionPatterns = current.objects.keys.associateWith { id ->
                                        workflowMapping.deviceSelection.entries.firstOrNull { it.value == id }?.key.orEmpty()
                                    }
                                    taskPatterns = current.objects.keys.associateWith { id ->
                                        workflowMapping.deviceActions[id].orEmpty()
                                    }
                                    message = "Automatic mappings created. Review the summary below before using EEG control."
                                } catch (exception: Exception) {
                                    error = exception.message ?: "Unable to create automatic mappings."
                                } finally {
                                    savingMappings = false
                                }
                            }
                        },
                    ) { Text(if (savingMappings) "Mapping…" else "Auto map devices and tasks") }

                    current.objects.values.forEach { obj ->
                        Spacer(Modifier.height(8.dp))
                        Text(obj.name, color = MindSpaceCyan, fontSize = 14.sp)
                        OutlinedTextField(
                            value = selectionPatterns[obj.objectId].orEmpty(),
                            onValueChange = { value -> selectionPatterns = selectionPatterns + (obj.objectId to value.uppercase().replace(" ", "")) },
                            label = { Text("Device selection sequence") },
                            singleLine = true,
                            modifier = Modifier.fillMaxWidth(),
                        )
                        supportedIntentTasks(obj).forEach { action ->
                            OutlinedTextField(
                                value = taskPatterns[obj.objectId]?.get(action).orEmpty(),
                                onValueChange = { value ->
                                    val updated = taskPatterns[obj.objectId].orEmpty() + (action to value.uppercase().replace(" ", ""))
                                    taskPatterns = taskPatterns + (obj.objectId to updated)
                                },
                                label = { Text("${taskActionLabel(obj, action)} sequence") },
                                singleLine = true,
                                modifier = Modifier.fillMaxWidth(),
                            )
                        }
                    }
                    OutlinedTextField(
                        value = removePattern,
                        onValueChange = { removePattern = it.uppercase().replace(" ", "") },
                        label = { Text("Deselect device sequence") },
                        singleLine = true,
                        modifier = Modifier.fillMaxWidth(),
                    )
                    Button(
                        enabled = !savingMappings && current.objects.isNotEmpty(),
                        onClick = {
                            scope.launch {
                                savingMappings = true
                                error = null
                                try {
                                    val selection = selectionPatterns.mapNotNull { (id, pattern) ->
                                        pattern.takeIf { it.isNotBlank() }?.let { it to id }
                                    }.toMap()
                                    val actions = current.objects.keys.associateWith { id -> taskPatterns[id].orEmpty() }
                                    workflowMapping = repository.saveIntentWorkflowMapping(
                                        IntentWorkflowMapping(
                                            deviceSelection = selection,
                                            deviceActions = actions,
                                            removeSequence = removePattern,
                                            autoMapped = false,
                                        ),
                                    )
                                    message = "Intent sequence mappings saved."
                                } catch (exception: Exception) {
                                    error = exception.message ?: "Unable to save intent mappings."
                                } finally {
                                    savingMappings = false
                                }
                            }
                        },
                    ) { Text(if (savingMappings) "Saving mappings…" else "Save mappings") }
                    Spacer(Modifier.height(8.dp))
                    Text("Mapping summary", color = MindSpaceText, fontSize = 14.sp)
                    Text(
                        "Select device: ${workflowMapping.deviceSelection.entries.joinToString { (sequence, id) -> "$sequence → ${current.objects[id]?.name ?: id}" }.ifBlank { "not mapped" }}",
                        color = MindSpaceTextSecondary,
                        fontSize = 11.sp,
                    )
                    workflowMapping.deviceActions.forEach { (id, mappings) ->
                        Text(
                            "${current.objects[id]?.name ?: id}: ${mappings.entries.joinToString { (action, sequence) -> "$sequence → ${taskActionLabel(current.objects[id], action)}" }}",
                            color = MindSpaceTextSecondary,
                            fontSize = 11.sp,
                        )
                    }
                    Text("Deselect: ${workflowMapping.removeSequence}", color = MindSpaceTextSecondary, fontSize = 11.sp)
                }
            }

            error?.let { Text(it, color = MindSpaceWarning, fontSize = 12.sp) }
            message?.let { Text(it, color = MindSpaceCyan, fontSize = 12.sp) }
        }
    }

    val pending = pendingAction
    if (pending != null) {
        val (action, obj) = pending
        val desiredState = if (action == "TURN_ON") "ON" else "OFF"
        AlertDialog(
            onDismissRequest = { if (!executing) pendingAction = null },
            title = { Text("Confirm virtual action") },
            text = {
                Text("Set ${obj.name} to $desiredState? This updates the saved Digital Twin state.")
            },
            confirmButton = {
                TextButton(
                    enabled = !executing,
                    onClick = {
                        scope.launch {
                            executing = true
                            error = null
                            message = null
                            try {
                                val result = repository.executeVirtualAction(action, obj.objectId)
                                refreshEnvironment()
                                message = result.message
                            } catch (exception: Exception) {
                                error = exception.message ?: "Virtual action failed."
                            } finally {
                                executing = false
                                pendingAction = null
                            }
                        }
                    },
                ) {
                    Text(if (executing) "Saving…" else "Confirm")
                }
            },
            dismissButton = {
                TextButton(
                    enabled = !executing,
                    onClick = { pendingAction = null },
                ) { Text("Cancel") }
            },
        )
    }

    pendingPropertyChange?.let { change ->
        val propertyLabel = change.obj.propertyLabels[change.propertyName]
            ?: change.propertyName.replace('_', ' ').replaceFirstChar { it.uppercase() }
        val currentValue = displayPropertyValue(change.obj.properties[change.propertyName])
        AlertDialog(
            onDismissRequest = { if (!executing) pendingPropertyChange = null },
            title = { Text("Confirm setting change") },
            text = {
                Text("Set ${change.obj.name} $propertyLabel from $currentValue to ${change.propertyValue}? The change will be saved to this room's Digital Twin.")
            },
            confirmButton = {
                TextButton(
                    enabled = !executing,
                    onClick = {
                        scope.launch {
                            executing = true
                            error = null
                            try {
                                val result = repository.executeVirtualAction(
                                    action = "SET_PROPERTY",
                                    target = change.obj.objectId,
                                    propertyName = change.propertyName,
                                    propertyValue = change.propertyValue,
                                )
                                refreshEnvironment()
                                message = result.message
                            } catch (exception: Exception) {
                                error = exception.message ?: "Unable to update this device setting."
                            } finally {
                                executing = false
                                pendingPropertyChange = null
                            }
                        }
                    },
                ) { Text(if (executing) "Saving…" else "Confirm") }
            },
            dismissButton = {
                TextButton(enabled = !executing, onClick = { pendingPropertyChange = null }) { Text("Cancel") }
            },
        )
    }

    pendingRemoval?.let { obj ->
        AlertDialog(
            onDismissRequest = { if (!executing) pendingRemoval = null },
            title = { Text("Remove virtual device") },
            text = { Text("Remove ${obj.name} from this room? Its saved device state and any existing intent mapping to it will be removed.") },
            confirmButton = {
                TextButton(
                    enabled = !executing,
                    onClick = {
                        scope.launch {
                            executing = true
                            error = null
                            try {
                                repository.removeVirtualDevice(obj.objectId)
                                refreshEnvironment()
                                workflowMapping = repository.getIntentWorkflowMapping()
                                selectionPatterns = environment?.objects?.keys?.associateWith { id ->
                                    workflowMapping.deviceSelection.entries.firstOrNull { it.value == id }?.key.orEmpty()
                                }.orEmpty()
                                taskPatterns = environment?.objects?.keys?.associateWith { id ->
                                    workflowMapping.deviceActions[id].orEmpty()
                                }.orEmpty()
                                message = "${obj.name} removed from your virtual room."
                            } catch (exception: Exception) {
                                error = exception.message ?: "Unable to remove this device."
                            } finally {
                                executing = false
                                pendingRemoval = null
                            }
                        }
                    },
                ) { Text("Remove") }
            },
            dismissButton = {
                TextButton(onClick = { pendingRemoval = null }, enabled = !executing) { Text("Cancel") }
            },
        )
    }
}

private fun supportedIntentTasks(obj: VirtualObject): List<String> = buildList {
    add("TURN_ON")
    add("TURN_OFF")
    if ("SET_SPEED" in obj.availableActions) {
        addAll(listOf("SET_SPEED_1", "SET_SPEED_2", "SET_SPEED_3"))
    }
    obj.propertyOptions.forEach { (propertyName, options) ->
        if (propertyName == "speed" && "SET_SPEED" in obj.availableActions) return@forEach
        options.forEach { option -> add("SET_PROPERTY:$propertyName:$option") }
    }
}

private fun displayPropertyValue(value: Any?): String = when (value) {
    null -> "Not set"
    is Double -> if (value % 1.0 == 0.0) value.toInt().toString() else value.toString()
    else -> value.toString()
}

private data class DeviceStateDraft(
    val name: String = "",
    val options: String = "",
    val initialValue: String = "",
)

private data class PendingPropertyChange(
    val obj: VirtualObject,
    val propertyName: String,
    val propertyValue: String,
)

private fun parseDeviceStateDrafts(drafts: List<DeviceStateDraft>): List<DevicePropertyDefinition> =
    drafts.mapNotNull { draft ->
        if (draft.name.isBlank() && draft.options.isBlank() && draft.initialValue.isBlank()) return@mapNotNull null
        require(draft.name.isNotBlank()) { "Enter a name for every additional setting." }
        val values = draft.options.split(',').map(String::trim).filter(String::isNotBlank)
        require(values.size >= 2) { "Each additional setting needs at least two allowed values." }
        require(values.distinctBy(String::lowercase).size == values.size) { "Allowed values must be unique." }
        require(draft.initialValue.trim() in values) { "Choose an initial value from the allowed values." }
        require(values.none { ':' in it }) { "Setting values cannot contain a colon." }
        DevicePropertyDefinition(draft.name.trim(), values, draft.initialValue.trim())
    }

private fun taskActionLabel(obj: VirtualObject?, action: String): String {
    if (obj == null) return action
    if (action.startsWith("SET_PROPERTY:")) {
        val parts = action.split(":", limit = 3)
        if (parts.size == 3) {
            val name = obj.propertyLabels[parts[1]] ?: parts[1].replace('_', ' ').replaceFirstChar { it.uppercase() }
            return "Set $name to ${parts[2]}"
        }
    }
    if (action.startsWith("SET_SPEED_")) return "Set speed to ${action.removePrefix("SET_SPEED_")}"
    return action.replace('_', ' ').lowercase().replaceFirstChar { it.uppercase() }
}

@Composable
private fun RoomPlan(objects: List<VirtualObject>) {
    val roomShape = RoundedCornerShape(18.dp)
    val rowCount = ((objects.size + 1) / 2).coerceAtLeast(1)
    val rowHeights = (0 until rowCount).map { rowIndex ->
        val propertyCount = objects.drop(rowIndex * 2).take(2).maxOfOrNull { it.properties.size } ?: 0
        maxOf(100.dp, 78.dp + (propertyCount * 18).dp)
    }
    val overviewHeight = maxOf(210.dp, 46.dp + rowHeights.fold(0.dp) { total, height -> total + height })
    Column {
        Text("Room overview", color = MindSpaceText, fontSize = 15.sp)
        Spacer(Modifier.height(8.dp))
        BoxWithConstraints(
            Modifier
                .fillMaxWidth()
                .height(overviewHeight)
                .clip(roomShape)
                .background(Color(0xFFEAF0EB))
                .border(1.dp, MindSpaceOutline, roomShape),
        ) {
            Canvas(Modifier.fillMaxSize()) {
                val gridColor = MindSpaceOutline
                for (line in 1..5) {
                    val x = size.width * line / 6f
                    val y = size.height * line / 6f
                    drawLine(gridColor, Offset(x, 0f), Offset(x, size.height), strokeWidth = 1f)
                    drawLine(gridColor, Offset(0f, y), Offset(size.width, y), strokeWidth = 1f)
                }
                drawRoundRect(
                    color = MindSpacePrimary,
                    style = Stroke(width = 3f),
                    cornerRadius = androidx.compose.ui.geometry.CornerRadius(22f, 22f),
                )
            }
            Text(
                "MINDSPACE DEMO ROOM",
                modifier = Modifier.align(Alignment.TopCenter).padding(top = 10.dp),
                color = MindSpaceTextSecondary,
                fontSize = 10.sp,
            )
            objects.forEachIndexed { index, obj ->
                val chipWidth = minOf(132.dp, (maxWidth - 28.dp) / 2)
                val x = if (index % 2 == 0) 10.dp else maxWidth - chipWidth - 10.dp
                val y = 34.dp + rowHeights.take(index / 2).fold(0.dp) { total, height -> total + height }
                Card(
                    modifier = Modifier.offset(x = x, y = y).width(chipWidth),
                    colors = CardDefaults.cardColors(containerColor = MindSpaceSurface),
                    border = androidx.compose.foundation.BorderStroke(1.dp, MindSpaceOutline),
                    elevation = CardDefaults.cardElevation(defaultElevation = 0.dp),
                ) {
                    Column(Modifier.padding(horizontal = 8.dp, vertical = 6.dp)) {
                        Surface(shape = RoundedCornerShape(8.dp), color = MindSpaceAccentSurface) {
                            Box(Modifier.size(30.dp), contentAlignment = Alignment.Center) {
                                Text(obj.objectType.take(2).uppercase(), color = MindSpacePrimary, fontSize = 9.sp, fontWeight = androidx.compose.ui.text.font.FontWeight.Bold)
                            }
                        }
                        Spacer(Modifier.height(5.dp))
                        Text(obj.name, color = MindSpaceText, fontSize = 10.sp, maxLines = 1)
                        Text(obj.state ?: "Unknown", color = MindSpaceCyan, fontSize = 10.sp)
                        obj.properties.entries.forEach { (key, value) ->
                            val label = obj.propertyLabels[key] ?: key.replace('_', ' ').replaceFirstChar { it.uppercase() }
                            Text("$label: ${displayPropertyValue(value)}", color = MindSpaceTextSecondary, fontSize = 9.sp, maxLines = 1)
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun VirtualObjectCard(
    obj: VirtualObject,
    enabled: Boolean,
    onAction: (String) -> Unit,
    onSetProperty: (String, String) -> Unit,
    onRemove: () -> Unit,
) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(containerColor = MindSpaceSurface),
        shape = RoundedCornerShape(15.dp),
        border = androidx.compose.foundation.BorderStroke(1.dp, MindSpaceOutline),
        elevation = CardDefaults.cardElevation(defaultElevation = 0.dp),
    ) {
        Column(Modifier.padding(16.dp)) {
            Text(obj.name, color = MindSpaceText, fontSize = 16.sp)
            Text(obj.objectType, color = MindSpaceTextSecondary, fontSize = 12.sp)
            Spacer(Modifier.height(8.dp))
            Text("State: ${obj.state ?: "Unknown"}", color = MindSpaceCyan)
            obj.properties.forEach { (propertyName, value) ->
                val label = obj.propertyLabels[propertyName]
                    ?: propertyName.replace('_', ' ').replaceFirstChar { it.uppercase() }
                val options = obj.propertyOptions[propertyName].orEmpty()
                var expanded by remember(obj.objectId, propertyName) { mutableStateOf(false) }
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Text("$label: ${displayPropertyValue(value)}", color = MindSpaceTextSecondary, fontSize = 13.sp)
                    if (options.isNotEmpty()) {
                        Box {
                            TextButton(enabled = enabled, onClick = { expanded = true }) { Text("Change") }
                            DropdownMenu(expanded = expanded, onDismissRequest = { expanded = false }) {
                                options.forEach { option ->
                                    DropdownMenuItem(
                                        text = { Text(option) },
                                        enabled = option != displayPropertyValue(value),
                                        onClick = {
                                            expanded = false
                                            onSetProperty(propertyName, option)
                                        },
                                    )
                                }
                            }
                        }
                    }
                }
            }
            obj.position?.takeIf { it.size >= 2 }?.let { position ->
                Text(
                    "Room position: (${position[0]}, ${position[1]})",
                    color = MindSpaceTextSecondary,
                    fontSize = 11.sp,
                )
            }
            Spacer(Modifier.height(10.dp))
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                if ("TURN_ON" in obj.availableActions) {
                    Button(
                        enabled = enabled && obj.state != "ON",
                        onClick = { onAction("TURN_ON") },
                    ) { Text("Turn on") }
                }
                if ("TURN_OFF" in obj.availableActions) {
                    OutlinedButton(
                        enabled = enabled && obj.state != "OFF",
                        onClick = { onAction("TURN_OFF") },
                    ) { Text("Turn off") }
                }
            }
            TextButton(enabled = enabled, onClick = onRemove) { Text("Remove device") }
        }
    }
}
