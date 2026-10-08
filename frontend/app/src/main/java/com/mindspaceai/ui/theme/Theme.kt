package com.mindspaceai.ui.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable

private val DarkColorScheme = darkColorScheme(
    primary = MindSpacePrimary,
    secondary = MindSpaceCyan,
    tertiary = MindSpacePurple,
    background = MindSpaceBackground,
    surface = MindSpaceSurface,
    surfaceVariant = MindSpaceSurfaceLight,
    onPrimary = androidx.compose.ui.graphics.Color.White,
    onSecondary = androidx.compose.ui.graphics.Color.Black,
    onTertiary = androidx.compose.ui.graphics.Color.White,
    onBackground = MindSpaceText,
    onSurface = MindSpaceText,
    onSurfaceVariant = MindSpaceTextSecondary
)

private val LightColorScheme = lightColorScheme(
    primary = MindSpacePrimary,
    secondary = MindSpaceCyan,
    tertiary = MindSpacePurple,
    background = androidx.compose.ui.graphics.Color(0xFFF5F6FC),
    surface = androidx.compose.ui.graphics.Color.White,
    surfaceVariant = androidx.compose.ui.graphics.Color(0xFFE8EAF3),
    onPrimary = androidx.compose.ui.graphics.Color.White,
    onSecondary = androidx.compose.ui.graphics.Color.Black,
    onTertiary = androidx.compose.ui.graphics.Color.White,
    onBackground = androidx.compose.ui.graphics.Color(0xFF11131A),
    onSurface = androidx.compose.ui.graphics.Color(0xFF11131A),
    onSurfaceVariant = androidx.compose.ui.graphics.Color(0xFF555B6E)
)

@Composable
fun MindSpaceAITheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    content: @Composable () -> Unit
) {
    val colorScheme = if (darkTheme) {
        DarkColorScheme
    } else {
        LightColorScheme
    }

    MaterialTheme(
        colorScheme = colorScheme,
        content = content
    )
}