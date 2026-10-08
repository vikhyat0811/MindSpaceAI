package com.mindspaceai.network

import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.POST
import retrofit2.http.Path

interface ApiService {
    @GET("health") suspend fun getHealth(): HealthResponse
    @GET("api/eeg/predict") suspend fun getEegInfo(): Map<String, Any?>
    @POST("api/eeg/predict") suspend fun predictEeg(@Body request: EEGWindowRequest): EEGPredictionResponse
    @POST("api/temporal/process") suspend fun processTemporal(@Body request: TemporalChunkRequest): List<IntentEvent>
    @POST("api/temporal/reset") suspend fun resetTemporal()
    @GET("api/digital-twin") suspend fun getDigitalTwin(): DigitalTwinState
    @GET("api/digital-twin/devices/{deviceId}") suspend fun getDigitalTwinDevice(@Path("deviceId") deviceId: String): DeviceState
    @POST("api/digital-twin/actions") suspend fun executeDigitalTwinAction(@Body request: DigitalTwinActionRequest): ActionResponse
    @GET("api/virtual-environment") suspend fun getVirtualEnvironment(): VirtualEnvironmentState
    @GET("api/virtual-environment/objects/{objectId}") suspend fun getVirtualObject(@Path("objectId") objectId: String): VirtualObject
    @POST("api/virtual-environment/actions") suspend fun executeVirtualAction(@Body request: VirtualActionRequest): VirtualActionResponse
}
