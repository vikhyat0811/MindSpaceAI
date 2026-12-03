package com.mindspaceai.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.ui.components.*
import com.mindspaceai.ui.theme.*

@Composable
fun SessionDetailsScreen(onBack: () -> Unit, onReturnDashboard: () -> Unit) {
    ScreenScaffold("Session details", onBack) {
        CardBox {
            Eyebrow("Prototype record")
            Spacer(Modifier.height(6.dp))
            Text("Session overview", color = MindSpaceText, fontSize = 19.sp, fontWeight = FontWeight.SemiBold)
            Spacer(Modifier.height(7.dp))
            Text("This page is a presentation placeholder until session-history endpoints are available in the backend.", color = MindSpaceTextSecondary, fontSize = 12.sp, lineHeight = 19.sp)
            Spacer(Modifier.height(14.dp))
            StatusPill("Sample view", false)
        }
        Spacer(Modifier.height(13.dp))
        CardBox {
            Eyebrow("Data path")
            Spacer(Modifier.height(6.dp))
            Text("Android  →  FastAPI  →  MongoDB", color = MindSpacePrimary, fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
            Spacer(Modifier.height(8.dp))
            Hairline()
            TextButton(onClick = onReturnDashboard, modifier = Modifier.fillMaxWidth()) {
                Text("Return to workspace  →")
            }
        }
    }
}
