package com.mindspaceai.navigation

sealed class Screen(val route: String) {
    data object Welcome : Screen("welcome")
    data object Login : Screen("login")
    data object Dashboard : Screen("dashboard")
    data object EEG : Screen("eeg")
    data object VirtualRooms : Screen("virtual_rooms")
    data object DigitalTwins : Screen("digital_twins")
    data object VirtualEnvironment : Screen("virtual_environment")
    data object DigitalTwin : Screen("digital_twin")
    data object RoomScan : Screen("room_scan")
    data object DigitalTwinAnalysis : Screen("digital_twin_analysis")
    data object DigitalTwinReady : Screen("digital_twin_ready")
    data object ActionSuggestion : Screen("action_suggestion")
    data object ActionExecution : Screen("action_execution")
    data object History : Screen("history")
    data object SessionDetails : Screen("session_details")
}
