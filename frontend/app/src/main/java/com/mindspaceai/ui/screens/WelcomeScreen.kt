package com.mindspaceai.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.ui.components.BrandMark
import com.mindspaceai.ui.components.Eyebrow
import com.mindspaceai.ui.components.FeatureCard
import com.mindspaceai.ui.components.PrimaryButton
import com.mindspaceai.ui.theme.*

@Composable
fun WelcomeScreen(onGetStarted: () -> Unit) {
    Column(
        Modifier
            .fillMaxSize()
            .background(MindSpaceBackground)
            .windowInsetsPadding(WindowInsets.safeDrawing)
            .verticalScroll(rememberScrollState())
            .padding(horizontal = 24.dp, vertical = 28.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Spacer(Modifier.height(18.dp))
        BrandMark(Modifier.size(58.dp))
        Spacer(Modifier.height(18.dp))
        Eyebrow("Neurotechnology · Human-centered control")
        Spacer(Modifier.height(9.dp))
        Text("MindSpaceAI", color = MindSpaceText, fontSize = 31.sp, fontWeight = FontWeight.SemiBold)
        Spacer(Modifier.height(30.dp))
        Text(
            "Your environment,\nshaped by intention.",
            color = MindSpaceText,
            fontSize = 26.sp,
            lineHeight = 33.sp,
            fontWeight = FontWeight.Medium,
            textAlign = TextAlign.Center,
        )
        Spacer(Modifier.height(10.dp))
        Text(
            "A thoughtful interface between EEG intent and a responsive digital environment.",
            color = MindSpaceTextSecondary,
            fontSize = 14.sp,
            lineHeight = 21.sp,
            textAlign = TextAlign.Center,
            modifier = Modifier.fillMaxWidth(0.88f),
        )
        Spacer(Modifier.height(28.dp))
        Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
            FeatureCard("01", "EEG intent detection", "Classify left and right motor imagery from uploaded recordings.")
            FeatureCard("02", "Temporal understanding", "Read intent as an ordered sequence across overlapping windows.")
            FeatureCard("03", "A personal digital room", "Review simulated devices and confirm their mapped actions.")
        }
        Spacer(Modifier.height(24.dp))
        PrimaryButton("Get started  →", onGetStarted, Modifier.fillMaxWidth())
        Spacer(Modifier.height(18.dp))
        Text("MINDSPACEAI  ·  RESEARCH PROTOTYPE", color = MindSpaceTextSecondary, fontSize = 10.sp, letterSpacing = 1.sp)
    }
}
