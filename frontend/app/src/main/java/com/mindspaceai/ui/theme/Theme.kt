package com.mindspaceai.ui.theme

import android.app.Activity
import android.os.Build
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext

private val MindSpaceDarkColorScheme = darkColorScheme(
    primary = MindSpacePrimary,
    secondary = MindSpaceCyan,
    tertiary = MindSpacePurple,

    background = MindSpaceBackground,
    surface = MindSpaceSurface,
    surfaceVariant = MindSpaceSurfaceLight,

    onPrimary = Color.White,
    onSecondary = Color.Black,
    onTertiary = Color.White,

    onBackground = MindSpaceText,
    onSurface = MindSpaceText,
    onSurfaceVariant = MindSpaceTextSecondary
)

private val MindSpaceLightColorScheme = lightColorScheme(
    primary = MindSpacePrimary,
    secondary = MindSpaceCyan,
    tertiary = MindSpacePurple,

    background = Color(0xFFF5F6FC),
    surface = Color.White,
    surfaceVariant = Color(0xFFE8EAF3),

    onPrimary = Color.White,
    onSecondary = Color.Black,
    onTertiary = Color.White,

    onBackground = Color(0xFF11131A),
    onSurface = Color(0xFF11131A),
    onSurfaceVariant = Color(0xFF555B6E)
)

@Composable
fun MindSpaceAITheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    dynamicColor: Boolean = false,
    content: @Composable () -> Unit
) {
    val colorScheme = when {
        darkTheme -> MindSpaceDarkColorScheme
        else -> MindSpaceLightColorScheme
    }

    MaterialTheme(
        colorScheme = colorScheme,
        typography = Typography,
        content = content
    )
}