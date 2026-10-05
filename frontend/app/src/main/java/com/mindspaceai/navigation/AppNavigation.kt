package com.mindspaceai.navigation
import com.mindspaceai.ui.screens.DashboardScreen
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import com.mindspaceai.ui.screens.WelcomeScreen
import com.mindspaceai.ui.screens.LoginScreen
import com.mindspaceai.ui.screens.VirtualEnvironmentScreen
import com.mindspaceai.ui.screens.DigitalTwinScreen
import com.mindspaceai.ui.screens.DigitalTwinAnalysisScreen
import com.mindspaceai.ui.screens.DigitalTwinReadyScreen
import com.mindspaceai.ui.screens.ActionSuggestionScreen
import com.mindspaceai.ui.screens.ActionExecutionScreen
import com.mindspaceai.ui.screens.HistoryScreen
import com.mindspaceai.ui.screens.SessionDetailsScreen
@Composable
fun AppNavigation() {

    var currentScreen by remember {
        mutableStateOf<Screen>(Screen.Welcome)
    }

    when (currentScreen) {

        Screen.Welcome -> {
            WelcomeScreen(
                onGetStarted = {
                    currentScreen = Screen.Login
                }
            )
        }

        Screen.Login -> {
            LoginScreen(
                onLogin = {
                    currentScreen = Screen.Dashboard
                },
                onSignUp = {
                    // Sign up screen will be added later
                },
                onBack = {
                    currentScreen = Screen.Welcome
                }
            )
        }
        Screen.Dashboard -> {
            DashboardScreen(
                onUploadEEG = {
                    // EEG screen will be added later
                },
                onVirtualEnvironment = {
                    currentScreen = Screen.VirtualEnvironment
                },
                onDigitalTwin = {
                    currentScreen = Screen.DigitalTwin
                },
                onHistory = {
                    currentScreen = Screen.History
                },
                onLogout = {
                    currentScreen = Screen.Login
                }
            )
        }




            Screen.VirtualEnvironment -> {
                VirtualEnvironmentScreen(
                    onBack = {
                        currentScreen = Screen.Dashboard
                    },
                    onStartSession = {
                        // Session functionality will be connected later
                    }
                )
            }
            // Virtual Environment will be added next

        Screen.DigitalTwin -> {
            DigitalTwinScreen(
                onBack = {
                    currentScreen = Screen.Dashboard
                },
                onEnableCamera = {
                    currentScreen = Screen.DigitalTwinAnalysis
                    // CameraX will be connected later
                },
                onUploadVideo = {
                    // Video picker will be connected later
                },
                onUploadPhotos = {
                    // Photo picker will be connected later
                }

            )
        }

        Screen.DigitalTwinAnalysis -> {
            DigitalTwinAnalysisScreen(
                onBack = {
                    currentScreen = Screen.DigitalTwin
                },
                onComplete = {
                    currentScreen = Screen.DigitalTwinReady
                }
            )
        }

        Screen.DigitalTwinReady -> {
            DigitalTwinReadyScreen(
                onBack = {
                    currentScreen = Screen.DigitalTwinAnalysis
                },
                onProceed = {
                    currentScreen = Screen.ActionSuggestion
                }
            )
        }

        Screen.ActionSuggestion -> {
            ActionSuggestionScreen(
                onBack = {
                    currentScreen = Screen.DigitalTwinReady
                },
                onConfirm = {
                    currentScreen = Screen.ActionExecution
                },
                onCancel = {
                    currentScreen = Screen.Dashboard
                }
            )
        }
        Screen.ActionExecution -> {
            ActionExecutionScreen(
                onBack = {
                    currentScreen = Screen.ActionSuggestion
                },
                onDone = {
                    currentScreen = Screen.Dashboard
                }
            )
        }
        Screen.History -> {
            HistoryScreen(
                onBack = {
                    currentScreen = Screen.Dashboard
                },
                onSessionClick = {
                    currentScreen = Screen.SessionDetails
                }
            )
        }

        Screen.SessionDetails -> {
            SessionDetailsScreen(
                onBack = {
                    currentScreen = Screen.History
                },
                onReturnDashboard = {
                    currentScreen = Screen.Dashboard
                }
            )
        }
    }
}