package com.mindspaceai.core

import android.content.Context
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.util.Base64
import java.nio.ByteBuffer
import java.security.KeyStore
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec


/** Stores the bearer token encrypted with an Android Keystore AES key. */
class AuthSessionStore(context: Context) {
    private val preferences = context.applicationContext.getSharedPreferences(
        PREFERENCES_NAME,
        Context.MODE_PRIVATE,
    )

    @Synchronized
    fun saveAccessToken(token: String) {
        val cipher = Cipher.getInstance(TRANSFORMATION)
        cipher.init(Cipher.ENCRYPT_MODE, getOrCreateKey())
        val ciphertext = cipher.doFinal(token.toByteArray(Charsets.UTF_8))
        val packed = ByteBuffer.allocate(cipher.iv.size + ciphertext.size)
            .put(cipher.iv)
            .put(ciphertext)
            .array()
        preferences.edit()
            .putString(KEY_ACCESS_TOKEN, Base64.encodeToString(packed, Base64.NO_WRAP))
            .apply()
    }

    @Synchronized
    fun accessToken(): String? {
        val encoded = preferences.getString(KEY_ACCESS_TOKEN, null) ?: return null
        return try {
            val packed = Base64.decode(encoded, Base64.NO_WRAP)
            val buffer = ByteBuffer.wrap(packed)
            val iv = ByteArray(GCM_IV_LENGTH)
            buffer.get(iv)
            val ciphertext = ByteArray(buffer.remaining())
            buffer.get(ciphertext)
            val cipher = Cipher.getInstance(TRANSFORMATION)
            cipher.init(Cipher.DECRYPT_MODE, getOrCreateKey(), GCMParameterSpec(GCM_TAG_LENGTH_BITS, iv))
            String(cipher.doFinal(ciphertext), Charsets.UTF_8)
        } catch (_: Exception) {
            clear()
            null
        }
    }

    fun saveSessionId(sessionId: String) {
        preferences.edit().putString(KEY_SESSION_ID, sessionId).apply()
    }

    fun sessionId(): String? = preferences.getString(KEY_SESSION_ID, null)

    fun saveLastIntentEventId(eventId: String?) {
        preferences.edit().putString(KEY_LAST_EVENT_ID, eventId).apply()
    }

    fun lastIntentEventId(): String? = preferences.getString(KEY_LAST_EVENT_ID, null)

    fun saveLastIntent(intent: String?) {
        preferences.edit().putString(KEY_LAST_INTENT, intent).apply()
    }

    fun lastIntent(): String? = preferences.getString(KEY_LAST_INTENT, null)

    fun saveActiveRoomId(roomId: String?) { preferences.edit().putString(KEY_ACTIVE_ROOM, roomId).apply() }
    fun activeRoomId(): String? = preferences.getString(KEY_ACTIVE_ROOM, null)

    @Synchronized
    fun clear() {
        preferences.edit().clear().apply()
    }

    private fun getOrCreateKey(): SecretKey {
        val keyStore = KeyStore.getInstance(ANDROID_KEYSTORE).apply { load(null) }
        (keyStore.getKey(KEY_ALIAS, null) as? SecretKey)?.let { return it }

        val generator = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, ANDROID_KEYSTORE)
        generator.init(
            KeyGenParameterSpec.Builder(
                KEY_ALIAS,
                KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT,
            )
                .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
                .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
                .setRandomizedEncryptionRequired(true)
                .build(),
        )
        return generator.generateKey()
    }

    private companion object {
        const val PREFERENCES_NAME = "mindspace_auth"
        const val KEY_ACCESS_TOKEN = "encrypted_access_token"
        const val KEY_SESSION_ID = "active_session_id"
        const val KEY_LAST_EVENT_ID = "last_intent_event_id"
        const val KEY_LAST_INTENT = "last_intent"
        const val KEY_ACTIVE_ROOM = "active_room_id"
        const val KEY_ALIAS = "mindspace_access_token_key"
        const val ANDROID_KEYSTORE = "AndroidKeyStore"
        const val TRANSFORMATION = "AES/GCM/NoPadding"
        const val GCM_IV_LENGTH = 12
        const val GCM_TAG_LENGTH_BITS = 128
    }
}
