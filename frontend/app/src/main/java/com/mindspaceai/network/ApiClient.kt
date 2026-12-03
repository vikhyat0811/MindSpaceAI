package com.mindspaceai.network

import android.content.Context
import com.mindspaceai.core.AuthSessionStore
import com.mindspaceai.core.NetworkConfig
import okhttp3.OkHttpClient
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory

object ApiClient {
    private lateinit var appContext: Context

    fun initialize(context: Context) {
        appContext = context.applicationContext
    }

    val authSessionStore: AuthSessionStore by lazy {
        check(::appContext.isInitialized) { "ApiClient.initialize(context) must be called first." }
        AuthSessionStore(appContext)
    }

    val apiService: ApiService by lazy {
        check(::appContext.isInitialized) { "ApiClient.initialize(context) must be called first." }
        val client = OkHttpClient.Builder()
            .addInterceptor { chain ->
                val token = authSessionStore.accessToken()
                val request = chain.request().newBuilder().apply {
                    token?.let {
                        header("Authorization", "Bearer $token")
                    }
                }.build()
                val response = chain.proceed(request)
                if (response.code == 401) authSessionStore.clear()
                response
            }
            .build()

        Retrofit.Builder()
            .baseUrl(NetworkConfig.BASE_URL)
            .client(client)
            .addConverterFactory(GsonConverterFactory.create())
            .build()
            .create(ApiService::class.java)
    }
}
