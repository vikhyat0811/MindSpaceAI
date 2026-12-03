package com.mindspaceai.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.network.*
import com.mindspaceai.repository.MindSpaceRepository
import com.mindspaceai.ui.components.*
import com.mindspaceai.ui.theme.*

@Composable
fun ActionExecutionScreen(
    repository: MindSpaceRepository,
    device: DeviceState?,
    action: String,
    previousResult: ActionResponse?,
    onBack: () -> Unit,
    onDone: () -> Unit,
    onResult: (ActionResponse) -> Unit,
) {
    var running by remember { mutableStateOf(false) }
    var result by remember { mutableStateOf(previousResult) }
    var error by remember { mutableStateOf<String?>(null) }

    ScreenScaffold("Action execution", onBack) {
        CardBox {
            Eyebrow("Explicit confirmation")
            Spacer(Modifier.height(6.dp))
            Text("Review before applying", color = MindSpaceText, fontSize = 19.sp, fontWeight = FontWeight.SemiBold)
            Spacer(Modifier.height(6.dp))
            Text("This simulated action updates the saved Digital Twin state.", color = MindSpaceTextSecondary, fontSize = 12.sp, lineHeight = 18.sp)
        }
        Spacer(Modifier.height(13.dp))
        CardBox {
            Eyebrow("Target device")
            Spacer(Modifier.height(8.dp))
            Text(device?.name ?: "No device selected", color = MindSpaceText, fontSize = 18.sp, fontWeight = FontWeight.SemiBold)
            Spacer(Modifier.height(3.dp))
            Text(device?.deviceType?.replace('_', ' ') ?: "", color = MindSpaceTextSecondary, fontSize = 12.sp)
            Spacer(Modifier.height(14.dp))
            Hairline()
            Row(Modifier.fillMaxWidth().padding(top = 13.dp), horizontalArrangement = Arrangement.SpaceBetween) {
                Column {
                    Eyebrow("Current state")
                    Spacer(Modifier.height(4.dp))
                    Text(device?.state ?: "—", color = MindSpaceText, fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
                }
                Column(horizontalAlignment = androidx.compose.ui.Alignment.End) {
                    Eyebrow("Requested action")
                    Spacer(Modifier.height(4.dp))
                    Text(action.replace('_', ' '), color = MindSpacePrimary, fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
                }
            }
        }
        Spacer(Modifier.height(13.dp))
        result?.let { completed ->
            CardBox {
                Eyebrow("Execution result")
                Spacer(Modifier.height(7.dp))
                StatusPill(if (completed.success) "Action completed" else "Action failed", completed.success)
                Spacer(Modifier.height(8.dp))
                Text(completed.message, color = MindSpaceTextSecondary, fontSize = 12.sp, lineHeight = 18.sp)
            }
            Spacer(Modifier.height(13.dp))
        }
        error?.let {
            Text(it, color = MindSpaceWarning, fontSize = 12.sp, lineHeight = 18.sp)
            Spacer(Modifier.height(10.dp))
        }
        PrimaryButton(
            text = if (running) "Executing…" else "Confirm and execute",
            onClick = { running = true; error = null },
            modifier = Modifier.fillMaxWidth(),
            enabled = !running && device != null,
        )
        TextButton(onClick = onDone, modifier = Modifier.fillMaxWidth()) { Text("Return to workspace") }

        LaunchedEffect(running) {
            if (running && device != null) {
                try {
                    val response = repository.executeDigitalTwinAction(device.deviceId, action)
                    result = response
                    onResult(response)
                } catch (e: Exception) {
                    error = e.message
                }
                running = false
            }
        }
    }
}
