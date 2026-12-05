package com.mindspaceai.network

import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.POST
import retrofit2.http.PUT
import retrofit2.http.PATCH
import retrofit2.http.DELETE
import retrofit2.http.Path
import retrofit2.http.Query
import okhttp3.RequestBody

interface ApiService {
    @GET("health") suspend fun getHealth(): HealthResponse
    @POST("api/auth/login") suspend fun login(@Body request: LoginRequest): AuthResponse
    @POST("api/auth/register") suspend fun register(@Body request: RegistrationRequest): AuthResponse
    @GET("api/users/me") suspend fun getCurrentUser(): CurrentUserResponse
    @POST("api/database/sessions") suspend fun createSession(@Body request: SessionCreateRequest): SessionResponse
    @GET("api/users/me/preferences/agentic-ai") suspend fun getAgenticAiPreferences(@Query("room_id") roomId: String): AgenticAiPreferences
    @PUT("api/users/me/preferences/agentic-ai") suspend fun updateAgenticAiPreferences(
        @Query("room_id") roomId: String,
        @Body request: IntentActionPreferencesRequest,
    ): AgenticAiPreferences
    @POST("api/eeg/predict") suspend fun predictEeg(@Body request: EEGWindowRequest): EEGPredictionResponse
    @POST("api/eeg/upload") suspend fun uploadEegRecording(
        @Query("file_name") fileName: String,
        @Query("session_id") sessionId: String,
        @Query("room_id") roomId: String,
        @Body body: RequestBody,
    ): EEGUploadResponse
    @POST("api/temporal/process") suspend fun processTemporal(@Body request: TemporalChunkRequest): TemporalProcessResponse
    @POST("api/temporal/reset") suspend fun resetTemporal(@Body request: SessionCreateRequest)
    @GET("api/digital-twin") suspend fun getDigitalTwin(@Query("room_id") roomId: String): DigitalTwinState
    @GET("api/digital-twin/rooms") suspend fun getDigitalTwins(): DigitalTwinsResponse
    @POST("api/digital-twin/analyze-room")
    suspend fun analyzeRoom(
        @Query("room_id") roomId: String,
        @Query("file_name") fileName: String,
        @Body body: RequestBody,
    ): RoomAnalysisResponse
    @GET("api/digital-twin/devices/{deviceId}") suspend fun getDigitalTwinDevice(@Path("deviceId") deviceId: String, @Query("room_id") roomId: String): DeviceState
    @POST("api/digital-twin/actions") suspend fun executeDigitalTwinAction(@Body request: DigitalTwinActionRequest): ActionResponse
    @GET("api/virtual-environment") suspend fun getVirtualEnvironment(@Query("room_id") roomId: String): VirtualEnvironmentState
    @POST("api/virtual-environment/selection/clear")
    suspend fun clearVirtualEnvironmentSelection(@Query("room_id") roomId: String): SelectionClearResponse
    @GET("api/virtual-environment/device-catalog") suspend fun getDeviceCatalog(): List<DeviceCatalogItem>
    @POST("api/virtual-environment/devices") suspend fun addVirtualDevice(@Query("room_id") roomId: String, @Body request: DeviceCreateRequest): DeviceMutationResponse
    @POST("api/virtual-environment/devices/import")
    suspend fun importRoomDevices(@Query("room_id") roomId: String, @Body request: RoomDeviceImportRequest): RoomDeviceImportResponse
    @DELETE("api/virtual-environment/devices/{deviceId}")
    suspend fun removeVirtualDevice(@Path("deviceId") deviceId: String, @Query("room_id") roomId: String)
    @GET("api/virtual-environment/objects/{objectId}") suspend fun getVirtualObject(@Path("objectId") objectId: String, @Query("room_id") roomId: String): VirtualObject
    @POST("api/virtual-environment/actions") suspend fun executeVirtualAction(@Body request: VirtualActionRequest): VirtualActionResponse
    @GET("api/users/me/preferences/intent-workflow") suspend fun getIntentWorkflowMapping(@Query("room_id") roomId: String): IntentWorkflowMapping
    @PUT("api/users/me/preferences/intent-workflow") suspend fun saveIntentWorkflowMapping(@Query("room_id") roomId: String, @Body mapping: IntentWorkflowMapping): IntentWorkflowMapping
    @POST("api/users/me/preferences/intent-workflow/auto-map") suspend fun autoMapIntentWorkflow(@Query("room_id") roomId: String): IntentWorkflowMapping
    @POST("api/virtual-environment/actions/confirm-sequence")
    suspend fun confirmSequenceAction(@Body request: SequenceActionConfirmationRequest): SequenceActionExecutionResponse
    @GET("api/virtual-rooms") suspend fun getVirtualRooms(): VirtualRoomsResponse
    @POST("api/virtual-rooms") suspend fun createVirtualRoom(@Body request: VirtualRoomCreateRequest): VirtualRoomSummary
    @PATCH("api/virtual-rooms/{roomId}") suspend fun renameVirtualRoom(
        @Path("roomId") roomId: String,
        @Body request: VirtualRoomCreateRequest,
    ): VirtualRoomSummary
    @DELETE("api/virtual-rooms/{roomId}") suspend fun deleteVirtualRoom(@Path("roomId") roomId: String)
}
