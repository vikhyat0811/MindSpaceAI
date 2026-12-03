package com.mindspaceai.navigation

import androidx.compose.runtime.*
import com.mindspaceai.network.*
import com.mindspaceai.repository.MindSpaceRepository
import com.mindspaceai.ui.screens.*

@Composable
fun AppNavigation() {
    val repo = remember { MindSpaceRepository() }
    var screen by remember {
        mutableStateOf<Screen>(if (repo.hasAuthenticatedSession()) Screen.Dashboard else Screen.Welcome)
    }
    var twin by remember { mutableStateOf<DigitalTwinState?>(null) }
    var selectedDevice by remember { mutableStateOf<DeviceState?>(null) }
    var selectedAction by remember { mutableStateOf("TURN_ON") }
    var actionResult by remember { mutableStateOf<ActionResponse?>(null) }
    var actionReturnScreen by remember { mutableStateOf<Screen>(Screen.VirtualEnvironment) }
    var scanRoomId by remember { mutableStateOf("") }
    var scanRoomName by remember { mutableStateOf("") }
    when (screen) {
        Screen.Welcome -> WelcomeScreen { screen = Screen.Login }
        Screen.Login -> LoginScreen(
            repository = repo,
            onAuthenticated = { screen = Screen.Dashboard },
            onBack = { screen = Screen.Welcome },
        )
        Screen.Dashboard -> DashboardScreen(
            onVirtualEnvironment = { screen = Screen.VirtualRooms },
            onDigitalTwin = { screen = Screen.DigitalTwins },
            onHistory = { screen = Screen.History },
            onLogout = { repo.logout(); screen = Screen.Login },
            repository = repo
        )
        Screen.EEG -> EEGScreen(
            repository = repo,
            onBack = { screen = Screen.VirtualEnvironment },
            onReviewIntent = { actionReturnScreen = Screen.VirtualEnvironment; screen = Screen.ActionSuggestion },
        )
        Screen.VirtualRooms -> VirtualRoomsScreen(
            repository = repo,
            digitalTwins = false,
            onBack = { screen = Screen.Dashboard },
            onOpenRoom = { screen = Screen.VirtualEnvironment },
            onAnalyzeRoom = {},
        )
        Screen.DigitalTwins -> VirtualRoomsScreen(
            repository = repo,
            digitalTwins = true,
            onBack = { screen = Screen.Dashboard },
            onOpenRoom = { screen = Screen.DigitalTwin },
            onAnalyzeRoom = { room ->
                scanRoomId = room.roomId
                scanRoomName = room.name
                screen = Screen.RoomScan
            },
        )
        Screen.VirtualEnvironment -> VirtualEnvironmentScreen(
            repository = repo,
            onBack = { screen = Screen.VirtualRooms },
            onUploadEEG = { screen = Screen.EEG },
        )
        Screen.DigitalTwin -> DigitalTwinScreen(
            repository = repo,
            onBack = { screen = Screen.DigitalTwins },
        )
        Screen.RoomScan -> AnalyzeRoomScreen(
            repository = repo,
            roomId = scanRoomId,
            roomName = scanRoomName,
            onBack = { screen = Screen.DigitalTwins },
            onDevicesAdded = { screen = Screen.DigitalTwins },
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
                actionReturnScreen = Screen.DigitalTwin
                screen = Screen.ActionSuggestion
            }
        )
        Screen.ActionSuggestion -> ActionSuggestionScreen(
            repository = repo,
            twin = twin,
            onBack = { screen = actionReturnScreen },
            onConfirm = { device, action ->
                selectedDevice = device
                selectedAction = action
                screen = Screen.ActionExecution
            },
            onCancel = { screen = actionReturnScreen }
        )
        Screen.ActionExecution -> ActionExecutionScreen(
            repository = repo,
            device = selectedDevice,
            action = selectedAction,
            previousResult = actionResult,
            onBack = { screen = Screen.ActionSuggestion },
            onDone = { screen = actionReturnScreen },
            onResult = { actionResult = it }
        )
        Screen.History -> HistoryScreen(onBack = { screen = Screen.Dashboard }, onSessionClick = { screen = Screen.SessionDetails })
        Screen.SessionDetails -> SessionDetailsScreen(onBack = { screen = Screen.History }, onReturnDashboard = { screen = Screen.Dashboard })
    }
}
