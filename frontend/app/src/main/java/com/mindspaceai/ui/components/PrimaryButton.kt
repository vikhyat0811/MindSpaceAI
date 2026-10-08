package com.mindspaceai.ui.components

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.mindspaceai.ui.theme.MindSpacePrimary

@Composable fun PrimaryButton(text: String, onClick: () -> Unit, modifier: Modifier = Modifier, enabled: Boolean = true) {
    Button(onClick, modifier.height(52.dp), enabled = enabled, colors = ButtonDefaults.buttonColors(containerColor = MindSpacePrimary), shape = MaterialTheme.shapes.large) {
        Text(text)
    }
}
