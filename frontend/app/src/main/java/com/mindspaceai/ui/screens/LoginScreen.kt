package com.mindspaceai.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.ui.components.PrimaryButton
import com.mindspaceai.ui.theme.*

@Composable fun LoginScreen(onLogin: () -> Unit, onSignUp: () -> Unit, onBack: () -> Unit) {
    var email by remember { mutableStateOf("") }; var password by remember { mutableStateOf("") }
    Column(Modifier.fillMaxSize().background(MindSpaceBackground).padding(24.dp), horizontalAlignment=Alignment.CenterHorizontally) {
        Spacer(Modifier.height(36.dp)); Text("🧠", fontSize=52.sp); Text("MindSpaceAI", color=MindSpaceText, style=MaterialTheme.typography.headlineMedium)
        Spacer(Modifier.height(24.dp)); Text("Welcome Back", color=MindSpaceText, style=MaterialTheme.typography.headlineSmall); Text("Prototype login", color=MindSpaceTextSecondary)
        Spacer(Modifier.height(22.dp)); OutlinedTextField(email, {email=it}, label={Text("Email")}, modifier=Modifier.fillMaxWidth())
        Spacer(Modifier.height(10.dp)); OutlinedTextField(password, {password=it}, label={Text("Password")}, visualTransformation=PasswordVisualTransformation(), modifier=Modifier.fillMaxWidth())
        Spacer(Modifier.height(18.dp)); PrimaryButton("Sign In", onLogin, Modifier.fillMaxWidth())
        Spacer(Modifier.height(8.dp)); TextButton(onClick=onLogin) { Text("Continue with Google (prototype)") }
        TextButton(onClick=onSignUp) { Text("Create account") }; TextButton(onClick=onBack) { Text("← Back") }
    }
}
