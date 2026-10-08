package com.mindspaceai.navigation

import androidx.compose.runtime.*
import com.mindspaceai.network.*
import com.mindspaceai.repository.MindSpaceRepository
import com.mindspaceai.ui.screens.*

@Composable
fun AppNavigation() {
    var screen by remember { mutableStateOf<Screen>(Screen.Welcome) }
    var twin by remember { mutableStateOf<DigitalTwinState?>(null) }
    var selectedDevice by remember { mutableStateOf<DeviceState?>(null) }
    var selectedAction by remember { mutableStateOf("TURN_ON") }
    var actionResult by remember { mutableStateOf<ActionResponse?>(null) }
    val repo = remember { MindSpaceRepository() }

    when (screen) {
        Screen.Welcome -> WelcomeScreen { screen = Screen.Login }
        Screen.Login -> LoginScreen(onLogin = { screen = Screen.Dashboard }, onSignUp = {}, onBack = { screen = Screen.Welcome })
        Screen.Dashboard -> DashboardScreen(
            onUploadEEG = { screen = Screen.EEG },
            onVirtualEnvironment = { screen = Screen.VirtualEnvironment },
            onDigitalTwin = { screen = Screen.DigitalTwin },
            onHistory = { screen = Screen.History },
            onLogout = { screen = Screen.Login },
            repository = repo
        )
        Screen.EEG -> EEGScreen(repository = repo, onBack = { screen = Screen.Dashboard })
        Screen.VirtualEnvironment -> VirtualEnvironmentScreen(repository = repo, onBack = { screen = Screen.Dashboard })
        Screen.DigitalTwin -> DigitalTwinScreen(
            repository = repo,
            onBack = { screen = Screen.Dashboard },
            onAnalysis = { screen = Screen.DigitalTwinAnalysis }
        )
        Screen.DigitalTwinAnalysis -> DigitalTwinAnalysisScreen(
            repository = repo,
            onBack = { screen = Screen.DigitalTwin },
            onComplete = { screen = Screen.DigitalTwinReady }
        )
        Screen.DigitalTwinReady -> DigitalTwinReadyScreen(
            repository = repo,
            onBack = { screen = Screen.DigitalTwinAnalysis },
            onProceed = {
                twin = twin
                screen = Screen.ActionSuggestion
            }
        )
        Screen.ActionSuggestion -> ActionSuggestionScreen(
            repository = repo,
            twin = twin,
            onBack = { screen = Screen.DigitalTwinReady },
            onConfirm = { device, action ->
                selectedDevice = device
                selectedAction = action
                screen = Screen.ActionExecution
            },
            onCancel = { screen = Screen.Dashboard }
        )
        Screen.ActionExecution -> ActionExecutionScreen(
            repository = repo,
            device = selectedDevice,
            action = selectedAction,
            previousResult = actionResult,
            onBack = { screen = Screen.ActionSuggestion },
            onDone = { screen = Screen.Dashboard },
            onResult = { actionResult = it }
        )
        Screen.History -> HistoryScreen(onBack = { screen = Screen.Dashboard }, onSessionClick = { screen = Screen.SessionDetails })
        Screen.SessionDetails -> SessionDetailsScreen(onBack = { screen = Screen.History }, onReturnDashboard = { screen = Screen.Dashboard })
    }
}
