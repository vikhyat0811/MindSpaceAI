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
fun DigitalTwinReadyScreen(repository: MindSpaceRepository, onBack: () -> Unit, onProceed: () -> Unit) {
    var twin by remember { mutableStateOf<DigitalTwinState?>(null) }
    LaunchedEffect(Unit) {
        runCatching { repository.getDigitalTwin() }.onSuccess { twin = it }
    }

    ScreenScaffold("Environment ready", onBack) {
        CardBox {
            Eyebrow("Digital Twin")
            Spacer(Modifier.height(7.dp))
            Text("Your room is ready", color = MindSpaceText, fontSize = 21.sp, fontWeight = FontWeight.SemiBold)
            Spacer(Modifier.height(6.dp))
            Text("The backend environment is available for controlled, confirmed software actions.", color = MindSpaceTextSecondary, fontSize = 12.sp, lineHeight = 19.sp)
            Spacer(Modifier.height(14.dp))
            StatusPill(if (twin != null) "Synchronized" else "Loading twin", twin != null)
        }
        Spacer(Modifier.height(13.dp))
        MetricTile("${twin?.environment?.devices?.size ?: "—"}", "DEVICES IN THE ROOM", Modifier.fillMaxWidth())
        Spacer(Modifier.height(13.dp))
        CardBox {
            Eyebrow("Prototype boundary")
            Spacer(Modifier.height(6.dp))
            Text("The room is a software simulation", color = MindSpaceText, fontSize = 15.sp, fontWeight = FontWeight.SemiBold)
            Spacer(Modifier.height(4.dp))
            Text("No physical devices are controlled. Actions are previewed and saved to your Digital Twin after confirmation.", color = MindSpaceTextSecondary, fontSize = 12.sp, lineHeight = 18.sp)
        }
        Spacer(Modifier.height(16.dp))
        PrimaryButton("Continue to controls  →", onProceed, Modifier.fillMaxWidth())
    }
}
