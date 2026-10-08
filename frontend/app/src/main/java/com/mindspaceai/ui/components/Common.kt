package com.mindspaceai.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.ui.theme.*

@Composable fun ScreenScaffold(title: String, onBack: (() -> Unit)? = null, content: @Composable ColumnScope.() -> Unit) {
    Column(Modifier.fillMaxSize().background(MindSpaceBackground).padding(20.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.fillMaxWidth()) {
            if (onBack != null) TextButton(onClick = onBack) { Text("←", fontSize = 24.sp, color = MindSpaceText) }
            Text(title, color = MindSpaceText, fontSize = 23.sp, fontWeight = FontWeight.Bold)
        }
        Spacer(Modifier.height(16.dp))
        Column(Modifier.fillMaxSize(), content = content)
    }
}

@Composable fun CardBox(modifier: Modifier = Modifier, content: @Composable ColumnScope.() -> Unit) {
    Card(modifier.fillMaxWidth(), shape = RoundedCornerShape(18.dp), colors = CardDefaults.cardColors(MindSpaceSurface)) {
        Column(Modifier.padding(18.dp), content = content)
    }
}

@Composable fun StatusPill(text: String, success: Boolean = true) {
    Surface(shape = RoundedCornerShape(50), color = if (success) MindSpaceSuccess.copy(alpha=.14f) else MindSpaceWarning.copy(alpha=.14f)) {
        Text(text, color = if (success) MindSpaceSuccess else MindSpaceWarning, fontSize = 12.sp, modifier = Modifier.padding(horizontal=12.dp, vertical=6.dp))
    }
}
