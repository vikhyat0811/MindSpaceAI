package com.mindspaceai.core

import com.mindspaceai.BuildConfig

object NetworkConfig {

    /**
     * Backend URL is supplied through BuildConfig.
     *
     * The actual URL is configured in the root local.properties file:
     *
     * mindspace.backend.url=http://<PC-LAN-IP>:8000/
     *
     * If no URL is provided, the Android Emulator address is used.
     */
    const val BASE_URL: String = BuildConfig.BACKEND_BASE_URL
}