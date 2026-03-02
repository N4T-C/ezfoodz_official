import 'package:firebase_core/firebase_core.dart' show FirebaseOptions;
import 'package:flutter/foundation.dart' show defaultTargetPlatform, kIsWeb, TargetPlatform;

/// Firebase configuration for EZFOODZ.
/// Generated from the provided Firebase project config.
class DefaultFirebaseOptions {
  static FirebaseOptions get currentPlatform {
    if (kIsWeb) {
      return web;
    }
    switch (defaultTargetPlatform) {
      case TargetPlatform.android:
        return android;
      case TargetPlatform.iOS:
        return ios;
      default:
        return web;
    }
  }

  static const FirebaseOptions web = FirebaseOptions(
    apiKey: 'AIzaSyAom58-XFC4yvjYiaIiPYpoilRVgB5E29g',
    appId: '1:164107786597:web:8b72a1cff9328982d4e98c',
    messagingSenderId: '164107786597',
    projectId: 'temp-bfe41',
    authDomain: 'temp-bfe41.firebaseapp.com',
    storageBucket: 'temp-bfe41.firebasestorage.app',
    measurementId: 'G-0MV6ZQ6LPP',
  );

  // NOTE: For Android, you need to download google-services.json from Firebase Console
  // and place it at android/app/google-services.json.
  // Then update the values below OR use FlutterFire CLI: `flutterfire configure`
  static const FirebaseOptions android = FirebaseOptions(
    apiKey: 'AIzaSyAoqf0gqdlvlFOqt1uwj17VyfO2hEXa0Vo',
    appId: '1:164107786597:android:4b1d94d91e9627ebd4e98c',
    messagingSenderId: '164107786597',
    projectId: 'temp-bfe41',
    storageBucket: 'temp-bfe41.firebasestorage.app',
  );

  static const FirebaseOptions ios = FirebaseOptions(
    apiKey: 'AIzaSyAom58-XFC4yvjYiaIiPYpoilRVgB5E29g',
    appId: '1:164107786597:web:8b72a1cff9328982d4e98c',
    messagingSenderId: '164107786597',
    projectId: 'temp-bfe41',
    storageBucket: 'temp-bfe41.firebasestorage.app',
    iosBundleId: 'com.example.ezfoodz',
  );
}
