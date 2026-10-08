package com.mindspaceai.ui.components

import androidx.compose.foundation.layout.*
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.ui.theme.*

@Composable fun FeatureCard(icon: String, title: String, description: String) {
    Card(Modifier.fillMaxWidth(), colors = CardDefaults.cardColors(MindSpaceSurface)) {
        Row(Modifier.padding(16.dp), horizontalArrangement = Arrangement.spacedBy(14.dp)) {
            Text(icon, fontSize = 25.sp)
            Column { Text(title, color = MindSpaceText, fontWeight = FontWeight.SemiBold); Spacer(Modifier.height(3.dp)); Text(description, color = MindSpaceTextSecondary, fontSize = 12.sp) }
        }
    }
}
