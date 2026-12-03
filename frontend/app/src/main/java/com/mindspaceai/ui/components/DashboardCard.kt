package com.mindspaceai.ui.components

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.ui.theme.*

@Composable
fun DashboardCard(icon: String, title: String, description: String, onClick: () -> Unit) {
    Card(
        modifier = Modifier.fillMaxWidth().clickable(onClick = onClick),
        colors = CardDefaults.cardColors(containerColor = MindSpaceSurface),
        shape = RoundedCornerShape(15.dp),
        border = BorderStroke(1.dp, MindSpaceOutline),
        elevation = CardDefaults.cardElevation(defaultElevation = 0.dp),
    ) {
        Row(
            Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 17.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(14.dp),
        ) {
            Surface(shape = RoundedCornerShape(11.dp), color = MindSpaceAccentSurface) {
                Text(
                    icon,
                    modifier = Modifier.widthIn(min = 38.dp).padding(horizontal = 8.dp, vertical = 10.dp),
                    color = MindSpacePrimary,
                    fontWeight = FontWeight.Bold,
                    fontSize = 11.sp,
                )
            }
            Column(Modifier.weight(1f)) {
                Text(title, color = MindSpaceText, fontWeight = FontWeight.SemiBold, fontSize = 15.sp)
                Spacer(Modifier.height(4.dp))
                Text(description, color = MindSpaceTextSecondary, fontSize = 12.sp, lineHeight = 18.sp)
            }
            Text("→", color = MindSpacePrimary, fontSize = 20.sp, fontWeight = FontWeight.Medium)
        }
    }
}
