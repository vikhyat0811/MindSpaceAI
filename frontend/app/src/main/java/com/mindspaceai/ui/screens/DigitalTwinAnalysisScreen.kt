package com.mindspaceai.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.network.DigitalTwinState
import com.mindspaceai.repository.MindSpaceRepository
import com.mindspaceai.ui.components.*
import com.mindspaceai.ui.theme.*

@Composable
fun DigitalTwinAnalysisScreen(repository: MindSpaceRepository, onBack: () -> Unit, onComplete: () -> Unit) {
    var loading by remember { mutableStateOf(false) }
    var result by remember { mutableStateOf<DigitalTwinState?>(null) }
    var error by remember { mutableStateOf<String?>(null) }

    ScreenScaffold("Room analysis", onBack) {
        CardBox {
            Eyebrow("Digital Twin")
            Spacer(Modifier.height(6.dp))
            Text("Review the room model", color = MindSpaceText, fontSize = 19.sp, fontWeight = FontWeight.SemiBold)
            Spacer(Modifier.height(6.dp))
            Text(
                "This prototype reads your current backend Digital Twin. Camera and room-perception tools are a later integration.",
                color = MindSpaceTextSecondary,
                fontSize = 12.sp,
                lineHeight = 19.sp,
            )
        }
        Spacer(Modifier.height(13.dp))
        CardBox {
            Eyebrow("Readiness")
            Spacer(Modifier.height(10.dp))
            ReadinessRow("Device inventory", "Available", true)
            Hairline()
            ReadinessRow("State synchronization", "Available", true)
            Hairline()
            ReadinessRow("Camera / room perception", "Not connected", false)
            result?.let {
                Spacer(Modifier.height(13.dp))
                MetricTile("${it.environment.devices.size}", "DEVICES IN YOUR TWIN", Modifier.fillMaxWidth())
            }
            error?.let {
                Spacer(Modifier.height(10.dp))
                Text(it, color = MindSpaceWarning, fontSize = 12.sp, lineHeight = 18.sp)
            }
        }
        Spacer(Modifier.height(15.dp))
        PrimaryButton(
            text = if (loading) "Reading twin…" else "Analyze current twin",
            onClick = { loading = true; error = null },
            modifier = Modifier.fillMaxWidth(),
            enabled = !loading,
        )
        LaunchedEffect(loading) {
            if (loading) {
                try {
                    result = repository.getDigitalTwin()
                    onComplete()
                } catch (e: Exception) {
                    error = e.message
                }
                loading = false
            }
        }
    }
}

@Composable
private fun ReadinessRow(label: String, value: String, available: Boolean) {
    Row(Modifier.fillMaxWidth().padding(vertical = 11.dp), horizontalArrangement = Arrangement.SpaceBetween) {
        Text(label, color = MindSpaceText, fontSize = 13.sp)
        StatusPill(value, available)
    }
}
