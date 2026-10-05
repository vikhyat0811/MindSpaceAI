package com.mindspaceai.navigation

sealed class Screen(
    val route: String
) {

    data object Welcome : Screen("welcome")

    data object Login : Screen("login")

    data object Dashboard : Screen("dashboard")

    data object VirtualEnvironment : Screen("virtual_environment")

    data object DigitalTwin : Screen("digital_twin")

    data object DigitalTwinAnalysis : Screen("digital_twin_analysis")

    data object DigitalTwinReady : Screen("digital_twin_ready")

    data object ActionSuggestion : Screen("action_suggestion")

    data object History : Screen("history")

    data object SessionDetails : Screen("session_details")

    data object ActionExecution : Screen(
        route = "action_execution"
    )

}