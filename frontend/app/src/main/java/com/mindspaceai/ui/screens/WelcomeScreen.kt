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
import com.mindspaceai.ui.components.FeatureCard
import com.mindspaceai.ui.components.PrimaryButton
import com.mindspaceai.ui.theme.*

@Composable fun WelcomeScreen(onGetStarted: () -> Unit) {
    Column(Modifier.fillMaxSize().background(MindSpaceBackground).verticalScroll(rememberScrollState()).padding(24.dp), horizontalAlignment = Alignment.CenterHorizontally) {
        Spacer(Modifier.height(42.dp)); Text("🧠", fontSize=58.sp); Spacer(Modifier.height(12.dp))
        Text("MindSpaceAI", color=MindSpaceText, fontSize=30.sp, fontWeight=FontWeight.Bold)
        Text("Think · Detect · Control", color=MindSpaceCyan, fontSize=14.sp)
        Spacer(Modifier.height(30.dp)); Text("Your thoughts, our intelligent environment.", color=MindSpaceText, fontSize=17.sp, textAlign=TextAlign.Center)
        Spacer(Modifier.height(24.dp))
        FeatureCard("🧠", "EEG Intent Detection", "EEGNeX classifies LEFT / RIGHT motor intent.")
        Spacer(Modifier.height(10.dp)); FeatureCard("⏱", "Temporal Intent Engine", "Sliding windows stabilize intent before action.")
        Spacer(Modifier.height(10.dp)); FeatureCard("🏠", "Digital Twin + Virtual Environment", "Test and execute device actions through the backend.")
        Spacer(Modifier.height(28.dp)); PrimaryButton("Get Started  →", onGetStarted, Modifier.fillMaxWidth())
        Spacer(Modifier.height(20.dp)); Text("MindSpaceAI • Prototype", color=MindSpaceTextSecondary, fontSize=12.sp)
    }
}
