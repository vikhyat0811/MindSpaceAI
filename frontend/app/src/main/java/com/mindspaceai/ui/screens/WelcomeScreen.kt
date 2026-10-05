package com.mindspaceai.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.ui.components.FeatureCard
import com.mindspaceai.ui.components.PrimaryButton
import com.mindspaceai.ui.theme.MindSpaceBackground
import com.mindspaceai.ui.theme.MindSpaceCyan
import com.mindspaceai.ui.theme.MindSpaceText
import com.mindspaceai.ui.theme.MindSpaceTextSecondary

@Composable
fun WelcomeScreen(
    onGetStarted: () -> Unit
) {
    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(MindSpaceBackground)
            .verticalScroll(rememberScrollState())
            .padding(
                horizontal = 24.dp,
                vertical = 28.dp
            ),
        horizontalAlignment = Alignment.CenterHorizontally
    ) {

        Spacer(
            modifier = Modifier.height(24.dp)
        )

        Box(
            modifier = Modifier
                .size(92.dp)
                .clip(
                    RoundedCornerShape(24.dp)
                )
                .background(
                    Color(0xFF111D3A)
                ),
            contentAlignment = Alignment.Center
        ) {
            Text(
                text = "🧠",
                fontSize = 48.sp
            )
        }

        Spacer(
            modifier = Modifier.height(18.dp)
        )

        Text(
            text = "MindSpaceAI",
            color = MindSpaceText,
            fontSize = 30.sp,
            fontWeight = FontWeight.Bold
        )

        Spacer(
            modifier = Modifier.height(6.dp)
        )

        Text(
            text = "Think · Detect · Control",
            color = MindSpaceCyan,
            fontSize = 14.sp,
            fontWeight = FontWeight.Medium
        )

        Spacer(
            modifier = Modifier.height(28.dp)
        )

        Text(
            text = "Your thoughts, our intelligent environment.",
            color = MindSpaceText,
            fontSize = 16.sp,
            fontWeight = FontWeight.Medium,
            textAlign = TextAlign.Center
        )

        Spacer(
            modifier = Modifier.height(28.dp)
        )

        FeatureCard(
            icon = "🧠",
            title = "Upload EEG Signals",
            description = "Upload EDF and other supported EEG formats."
        )

        Spacer(
            modifier = Modifier.height(12.dp)
        )

        FeatureCard(
            icon = "⚡",
            title = "Intelligent Intention Detection",
            description = "Detect your actual intention using our intelligent system."
        )

        Spacer(
            modifier = Modifier.height(12.dp)
        )

        FeatureCard(
            icon = "🌐",
            title = "Virtual & Real Environment",
            description = "Test your detected intention in a virtual or real environment."
        )

        Spacer(
            modifier = Modifier.height(32.dp)
        )

        PrimaryButton(
            text = "Get Started  →",
            onClick = onGetStarted,
            modifier = Modifier.fillMaxWidth()
        )

        Spacer(
            modifier = Modifier.height(16.dp)
        )

        Text(
            text = "MindSpaceAI",
            color = MindSpaceTextSecondary,
            fontSize = 12.sp
        )

        Spacer(
            modifier = Modifier.height(10.dp)
        )
    }
}