package com.mindspaceai.ui.components

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.ui.theme.*

@Composable fun DashboardCard(icon: String, title: String, description: String, onClick: () -> Unit) {
    Card(Modifier.fillMaxWidth().clickable(onClick = onClick), colors = CardDefaults.cardColors(MindSpaceSurface), shape = MaterialTheme.shapes.large) {
        Row(Modifier.padding(16.dp), horizontalArrangement = Arrangement.spacedBy(14.dp)) {
            Text(icon, fontSize = 28.sp)
            Column(Modifier.weight(1f)) {
                Text(title, color = MindSpaceText, fontWeight = FontWeight.SemiBold, fontSize = 16.sp)
                Spacer(Modifier.height(4.dp))
                Text(description, color = MindSpaceTextSecondary, fontSize = 12.sp, lineHeight = 18.sp)
            }
            Text("›", color = MindSpaceCyan, fontSize = 28.sp)
        }
    }
}
