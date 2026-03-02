import 'package:shared_preferences/shared_preferences.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import 'api_config.dart';

/// Handles authentication state and API calls.
class AuthService {
  static String? token;
  static int? userId;
  static String? username;
  static String? email;

  /// Load saved session from shared preferences.
  static Future<bool> loadSession() async {
    final prefs = await SharedPreferences.getInstance();
    token = prefs.getString('token');
    userId = prefs.getInt('userId');
    username = prefs.getString('username');
    email = prefs.getString('email');
    return token != null;
  }

  /// Save session to shared preferences.
  static Future<void> saveSession(Map<String, dynamic> data) async {
    final prefs = await SharedPreferences.getInstance();
    token = data['token'];
    userId = data['user_id'];
    username = data['username'] ?? '';
    email = data['email'] ?? '';
    await prefs.setString('token', token!);
    await prefs.setInt('userId', userId!);
    await prefs.setString('username', username!);
    await prefs.setString('email', email!);
  }

  /// Clear session (logout).
  static Future<void> clearSession() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.clear();
    token = null;
    userId = null;
    username = null;
    email = null;
  }

  /// Email/password login.
  static Future<Map<String, dynamic>> login(String emailAddr, String password) async {
    final r = await http.post(
      Uri.parse("${ApiConfig.baseUrl}/auth/login"),
      body: {"email": emailAddr, "password": password},
    );
    if (r.statusCode == 200) {
      final data = jsonDecode(r.body);
      await saveSession(data);
      return {"success": true};
    } else {
      final err = jsonDecode(r.body);
      return {"success": false, "error": err["detail"] ?? "Login failed"};
    }
  }

  /// Email/password register.
  static Future<Map<String, dynamic>> register(String emailAddr, String password, String uname) async {
    final r = await http.post(
      Uri.parse("${ApiConfig.baseUrl}/auth/register"),
      body: {"email": emailAddr, "password": password, "username": uname},
    );
    if (r.statusCode == 200) {
      final data = jsonDecode(r.body);
      await saveSession(data);
      return {"success": true};
    } else {
      final err = jsonDecode(r.body);
      return {"success": false, "error": err["detail"] ?? "Registration failed"};
    }
  }

  /// Google sign-in → send to backend.
  static Future<Map<String, dynamic>> googleAuth(String emailAddr, String uid, String displayName) async {
    final r = await http.post(
      Uri.parse("${ApiConfig.baseUrl}/auth/google"),
      body: {"email": emailAddr, "firebase_uid": uid, "username": displayName},
    );
    if (r.statusCode == 200) {
      final data = jsonDecode(r.body);
      await saveSession(data);
      return {"success": true};
    } else {
      final err = jsonDecode(r.body);
      return {"success": false, "error": err["detail"] ?? "Google auth failed"};
    }
  }

  /// Get auth headers for API calls.
  static Map<String, String> authHeaders() {
    return {
      "Authorization": "Bearer ${token ?? ''}",
      "Content-Type": "application/json",
    };
  }
}
