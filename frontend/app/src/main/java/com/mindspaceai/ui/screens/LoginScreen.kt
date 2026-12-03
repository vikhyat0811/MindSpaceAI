package com.mindspaceai.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.repository.MindSpaceRepository
import com.mindspaceai.ui.components.BrandMark
import com.mindspaceai.ui.components.Eyebrow
import com.mindspaceai.ui.components.PrimaryButton
import com.mindspaceai.ui.theme.*
import kotlinx.coroutines.launch

@Composable
fun LoginScreen(
    repository: MindSpaceRepository,
    onAuthenticated: () -> Unit,
    onBack: () -> Unit,
) {
    var isRegistering by remember { mutableStateOf(false) }
    var name by remember { mutableStateOf("") }
    var email by remember { mutableStateOf("") }
    var password by remember { mutableStateOf("") }
    var busy by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf<String?>(null) }
    val scope = rememberCoroutineScope()

    Column(
        Modifier
            .fillMaxSize()
            .background(MindSpaceBackground)
            .windowInsetsPadding(WindowInsets.safeDrawing)
            .verticalScroll(rememberScrollState())
            .padding(horizontal = 24.dp, vertical = 22.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            TextButton(onClick = onBack) { Text("←  Back", color = MindSpacePrimary) }
        }
        Spacer(Modifier.height(14.dp))
        BrandMark()
        Spacer(Modifier.height(20.dp))
        Eyebrow(if (isRegistering) "Create your workspace" else "Welcome back")
        Spacer(Modifier.height(7.dp))
        Text(
            if (isRegistering) "Start with MindSpaceAI" else "Sign in to continue",
            color = MindSpaceText,
            fontSize = 25.sp,
            fontWeight = FontWeight.SemiBold,
        )
        Spacer(Modifier.height(7.dp))
        Text(
            "Your EEG workspace and virtual environment, together in one place.",
            color = MindSpaceTextSecondary,
            fontSize = 13.sp,
            lineHeight = 20.sp,
            modifier = Modifier.fillMaxWidth(0.9f),
        )
        Spacer(Modifier.height(24.dp))

        Surface(
            modifier = Modifier.fillMaxWidth(),
            shape = MaterialTheme.shapes.large,
            color = MindSpaceSurface,
            border = androidx.compose.foundation.BorderStroke(1.dp, MindSpaceOutline),
        ) {
            Column(Modifier.padding(20.dp)) {
                if (isRegistering) {
                    OutlinedTextField(
                        value = name,
                        onValueChange = { name = it },
                        label = { Text("Name") },
                        singleLine = true,
                        shape = MaterialTheme.shapes.medium,
                        modifier = Modifier.fillMaxWidth(),
                    )
                    Spacer(Modifier.height(12.dp))
                }
                OutlinedTextField(
                    value = email,
                    onValueChange = { email = it },
                    label = { Text("Email address") },
                    singleLine = true,
                    shape = MaterialTheme.shapes.medium,
                    modifier = Modifier.fillMaxWidth(),
                )
                Spacer(Modifier.height(12.dp))
                OutlinedTextField(
                    value = password,
                    onValueChange = { password = it },
                    label = { Text("Password") },
                    visualTransformation = PasswordVisualTransformation(),
                    singleLine = true,
                    shape = MaterialTheme.shapes.medium,
                    modifier = Modifier.fillMaxWidth(),
                )
                Spacer(Modifier.height(18.dp))
                PrimaryButton(
                    text = if (busy) "Connecting…" else if (isRegistering) "Create account" else "Sign in",
                    onClick = {
                        error = null
                        scope.launch {
                            busy = true
                            try {
                                if (isRegistering) {
                                    repository.register(name.trim(), email.trim(), password)
                                } else {
                                    repository.login(email.trim(), password)
                                }
                                onAuthenticated()
                            } catch (exception: Exception) {
                                error = exception.message ?: "Unable to connect to the backend."
                            } finally {
                                busy = false
                            }
                        }
                    },
                    modifier = Modifier.fillMaxWidth(),
                    enabled = !busy && email.isNotBlank() && password.isNotBlank() && (!isRegistering || name.isNotBlank()),
                )
                if (busy) {
                    Spacer(Modifier.height(13.dp))
                    LinearProgressIndicator(Modifier.fillMaxWidth(), color = MindSpacePrimary)
                }
                error?.let {
                    Spacer(Modifier.height(12.dp))
                    Text(it, color = MindSpaceWarning, fontSize = 12.sp, lineHeight = 18.sp)
                }
            }
        }
        TextButton(enabled = !busy, onClick = { isRegistering = !isRegistering; error = null }) {
            Text(if (isRegistering) "Already have an account? Sign in" else "New to MindSpaceAI? Create an account")
        }
    }
}
