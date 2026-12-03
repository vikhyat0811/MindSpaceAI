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
fun HistoryScreen(onBack: () -> Unit, onSessionClick: () -> Unit) {
    ScreenScaffold("History", onBack) {
        CardBox {
            Eyebrow("Sessions")
            Spacer(Modifier.height(6.dp))
            Text("Your work, in context", color = MindSpaceText, fontSize = 19.sp, fontWeight = FontWeight.SemiBold)
            Spacer(Modifier.height(6.dp))
            Text("A timeline for EEG recordings and environment actions will live here as the history API is connected.", color = MindSpaceTextSecondary, fontSize = 12.sp, lineHeight = 19.sp)
        }
        Spacer(Modifier.height(14.dp))
        CardBox {
            EmptyState(
                "No session history yet",
                "The current Android prototype does not expose live session records.",
            )
            Hairline()
            TextButton(onClick = onSessionClick, modifier = Modifier.fillMaxWidth()) {
                Text("View prototype session  →")
            }
        }
    }
}
