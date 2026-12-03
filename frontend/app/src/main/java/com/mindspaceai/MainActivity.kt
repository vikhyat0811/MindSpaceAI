package com.mindspaceai

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import com.mindspaceai.network.ApiClient
import com.mindspaceai.navigation.AppNavigation
import com.mindspaceai.ui.theme.MindSpaceAITheme

class MainActivity : ComponentActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        ApiClient.initialize(applicationContext)

        setContent {
            MindSpaceAITheme {
                AppNavigation()
            }
        }
    }
}
