package com.mindspaceai.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.network.*
import com.mindspaceai.repository.MindSpaceRepository
import com.mindspaceai.ui.components.*
import com.mindspaceai.ui.theme.*
import kotlinx.coroutines.launch


@Composable
fun ActionSuggestionScreen(
    repository: MindSpaceRepository,
    twin: DigitalTwinState?,
    onBack: () -> Unit,
    onConfirm: (DeviceState, String) -> Unit,
    onCancel: () -> Unit,
) {
    var liveTwin by remember { mutableStateOf(twin) }
    var mappings by remember { mutableStateOf<Map<String, IntentActionMapping>>(emptyMap()) }
    var error by remember { mutableStateOf<String?>(null) }
    var saving by remember { mutableStateOf(false) }
    var editingIntent by remember { mutableStateOf(repository.lastIntent() ?: "LEFT") }
    var selectedTool by remember { mutableStateOf("TURN_ON") }
    var selectedDeviceId by remember { mutableStateOf("") }
    var deviceMenuExpanded by remember { mutableStateOf(false) }
    val latestIntent = remember { repository.lastIntent() }
    val latestEventId = remember { repository.lastIntentEventId() }
    val scope = rememberCoroutineScope()
    val devices = liveTwin?.environment?.devices.orEmpty()

    LaunchedEffect(Unit) {
        try {
            liveTwin = repository.getDigitalTwin()
            mappings = repository.getIntentActionMappings()
        } catch (exception: Exception) {
            error = exception.message ?: "Unable to load Digital Twin preferences."
        }
    }

    LaunchedEffect(editingIntent, mappings, devices) {
        val existing = mappings[editingIntent]
        selectedTool = existing?.tool ?: if (editingIntent == "LEFT") "TURN_ON" else "TURN_OFF"
        selectedDeviceId = existing?.targetDeviceId ?: devices.firstOrNull()?.deviceId.orEmpty()
    }

    val activeMapping = latestIntent?.let { mappings[it] }
    val configuredAction = activeMapping?.let { mapping ->
        devices.firstOrNull { it.deviceId == mapping.targetDeviceId }?.let { device ->
            device to mapping.tool
        }
    }
    val actionAlreadyApplied = configuredAction?.let { (device, tool) ->
        (tool == "TURN_ON" && device.state == "ON") || (tool == "TURN_OFF" && device.state == "OFF")
    } ?: false

    ScreenScaffold("Action Suggestion", onBack) {
        CardBox {
            Text("Validated EEG intent", color = MindSpaceText, fontSize = 18.sp)
            Spacer(Modifier.height(8.dp))
            Text(
                latestIntent?.let { "Latest stable intent: $it" } ?: "No stable intent event is available yet.",
                color = if (latestIntent == null) MindSpaceWarning else MindSpaceCyan,
            )
            if (latestEventId != null) {
                Text("The intent is linked to a saved EEG event.", color = MindSpaceTextSecondary, fontSize = 12.sp)
            }
        }
        Spacer(Modifier.height(12.dp))
        CardBox {
            Text("Intent-to-action mappings", color = MindSpaceText, fontSize = 18.sp)
            Spacer(Modifier.height(8.dp))
            Text("Choose a permitted action and target for each intent. Execution still requires your confirmation.", color = MindSpaceTextSecondary, fontSize = 12.sp)
            Spacer(Modifier.height(12.dp))
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                listOf("LEFT", "RIGHT").forEach { intent ->
                    if (editingIntent == intent) {
                        Button(onClick = { editingIntent = intent }) { Text(intent) }
                    } else {
                        OutlinedButton(onClick = { editingIntent = intent }) { Text(intent) }
                    }
                }
            }
            Spacer(Modifier.height(8.dp))
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                listOf("TURN_ON", "TURN_OFF").forEach { action ->
                    if (selectedTool == action) {
                        Button(onClick = { selectedTool = action }) { Text(action) }
                    } else {
                        OutlinedButton(onClick = { selectedTool = action }) { Text(action) }
                    }
                }
            }
            Spacer(Modifier.height(8.dp))
            Box {
                OutlinedButton(onClick = { deviceMenuExpanded = true }, enabled = devices.isNotEmpty()) {
                    Text(devices.firstOrNull { it.deviceId == selectedDeviceId }?.name ?: "Choose a device")
                }
                DropdownMenu(expanded = deviceMenuExpanded, onDismissRequest = { deviceMenuExpanded = false }) {
                    devices.forEach { device ->
                        DropdownMenuItem(
                            text = { Text("${device.name} (${device.deviceType})") },
                            onClick = { selectedDeviceId = device.deviceId; deviceMenuExpanded = false },
                        )
                    }
                }
            }
            Spacer(Modifier.height(10.dp))
            PrimaryButton(
                text = if (saving) "Saving…" else "Save $editingIntent mapping",
                onClick = {
                    scope.launch {
                        saving = true
                        error = null
                        try {
                            mappings = repository.saveIntentActionMapping(
                                editingIntent,
                                IntentActionMapping(selectedTool, selectedDeviceId),
                            )
                        } catch (exception: Exception) {
                            error = exception.message ?: "Unable to save mapping."
                        } finally {
                            saving = false
                        }
                    }
                },
                modifier = Modifier.fillMaxWidth(),
                enabled = !saving && selectedDeviceId.isNotBlank(),
            )
            error?.let { Text(it, color = MindSpaceWarning, fontSize = 12.sp) }
        }
        Spacer(Modifier.height(12.dp))
        CardBox {
            Text("Suggested action", color = MindSpaceText, fontSize = 18.sp)
            Spacer(Modifier.height(8.dp))
            if (configuredAction != null) {
                Text("${configuredAction.first.name}: ${configuredAction.second}", color = MindSpaceCyan)
                Text("Current device state: ${configuredAction.first.state}", color = MindSpaceTextSecondary, fontSize = 12.sp)
                if (actionAlreadyApplied) {
                    Text("That device is already in the mapped state.", color = MindSpaceWarning, fontSize = 12.sp)
                }
            } else {
                Text("Save a mapping for the latest stable intent to prepare an action.", color = MindSpaceTextSecondary, fontSize = 12.sp)
            }
            Spacer(Modifier.height(12.dp))
            PrimaryButton(
                text = "Confirm & Execute",
                onClick = { configuredAction?.let { onConfirm(it.first, it.second) } },
                modifier = Modifier.fillMaxWidth(),
                enabled = latestIntent != null && latestEventId != null && configuredAction != null && !actionAlreadyApplied,
            )
            TextButton(onClick = onCancel, modifier = Modifier.fillMaxWidth()) { Text("Cancel") }
        }
    }
}
