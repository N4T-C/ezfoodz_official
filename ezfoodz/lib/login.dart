import 'package:flutter/material.dart';
import 'package:flutter/foundation.dart' show kIsWeb, defaultTargetPlatform, TargetPlatform;
import 'package:firebase_auth/firebase_auth.dart';
import 'package:google_sign_in/google_sign_in.dart';
import 'auth_service.dart';
import 'signup_mail.dart';
import 'restaurants_page.dart';

class LoginPage extends StatefulWidget {
  const LoginPage({super.key});

  @override
  _LoginPageState createState() => _LoginPageState();
}

class _LoginPageState extends State<LoginPage> {
  final emailCtrl = TextEditingController();
  final passCtrl = TextEditingController();
  bool loading = false;
  String? error;

  void go() {
    Navigator.pushAndRemoveUntil(
      context,
      MaterialPageRoute(builder: (_) => RestaurantsPage()),
      (_) => false,
    );
  }

  Future<void> doLogin() async {
    if (emailCtrl.text.isEmpty || passCtrl.text.isEmpty) {
      setState(() => error = "Please fill in all fields");
      return;
    }
    setState(() { loading = true; error = null; });
    final result = await AuthService.login(emailCtrl.text.trim(), passCtrl.text);
    setState(() => loading = false);
    if (result["success"]) {
      go();
    } else {
      setState(() => error = result["error"]);
    }
  }

  Future<void> doGoogleLogin() async {
    setState(() { loading = true; error = null; });
    try {
      final GoogleSignIn gsi = GoogleSignIn(scopes: ['email']);
      final GoogleSignInAccount? gAccount = await gsi.signIn();
      if (gAccount == null) {
        setState(() => loading = false);
        return;
      }
      final GoogleSignInAuthentication gAuth = await gAccount.authentication;
      final credential = GoogleAuthProvider.credential(
        accessToken: gAuth.accessToken,
        idToken: gAuth.idToken,
      );
      final userCred = await FirebaseAuth.instance.signInWithCredential(credential);
      final user = userCred.user!;
      final result = await AuthService.googleAuth(
        user.email!,
        user.uid,
        user.displayName ?? user.email!.split('@')[0],
      );
      setState(() => loading = false);
      if (result["success"]) {
        go();
      } else {
        setState(() => error = result["error"]);
      }
    } catch (e) {
      setState(() { loading = false; error = "Google sign-in failed: $e"; });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFFFFF8F0),
      body: Container(
        decoration: const BoxDecoration(
          gradient: LinearGradient(
            begin: Alignment.topCenter,
            end: Alignment.bottomCenter,
            colors: [Color(0xFFFF6B35), Color(0xFFFFF8F0)],
            stops: [0.0, 0.45],
          ),
        ),
        child: SafeArea(
          child: Center(
            child: SingleChildScrollView(
              padding: const EdgeInsets.all(24),
              child: Column(
                children: [
                  // Logo / hero area
                  const SizedBox(height: 20),
                  const Text('🍽️', style: TextStyle(fontSize: 52)),
                  const SizedBox(height: 10),
                  const Text(
                    'EZFOODZ',
                    style: TextStyle(
                      fontSize: 34,
                      fontWeight: FontWeight.w900,
                      color: Colors.white,
                      letterSpacing: -1,
                    ),
                  ),
                  const SizedBox(height: 4),
                  const Text(
                    'Campus Food Ordering',
                    style: TextStyle(color: Colors.white70, fontSize: 14, fontWeight: FontWeight.w500),
                  ),
                  const SizedBox(height: 36),

                  // Login card
                  Container(
                    constraints: const BoxConstraints(maxWidth: 420),
                    padding: const EdgeInsets.all(28),
                    decoration: BoxDecoration(
                      color: Colors.white,
                      borderRadius: BorderRadius.circular(24),
                      boxShadow: [
                        BoxShadow(
                          color: const Color(0xFFFF6B35).withValues(alpha: 0.15),
                          blurRadius: 40,
                          offset: const Offset(0, 12),
                        ),
                      ],
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        const Text(
                          'Welcome back!',
                          style: TextStyle(fontSize: 22, fontWeight: FontWeight.w800, color: Color(0xFF1C1008)),
                        ),
                        const SizedBox(height: 4),
                        const Text(
                          'Sign in to order delicious food',
                          style: TextStyle(color: Color(0xFF7A5C45), fontSize: 13),
                        ),
                        const SizedBox(height: 24),

                        TextField(
                          controller: emailCtrl,
                          keyboardType: TextInputType.emailAddress,
                          decoration: const InputDecoration(
                            hintText: 'Email address',
                            prefixIcon: Icon(Icons.email_outlined, color: Color(0xFFB8967A)),
                          ),
                        ),
                        const SizedBox(height: 14),
                        TextField(
                          controller: passCtrl,
                          obscureText: true,
                          decoration: const InputDecoration(
                            hintText: 'Password',
                            prefixIcon: Icon(Icons.lock_outline, color: Color(0xFFB8967A)),
                          ),
                          onSubmitted: (_) => doLogin(),
                        ),
                        const SizedBox(height: 20),

                        ElevatedButton(
                          onPressed: loading ? null : doLogin,
                          child: loading
                              ? const SizedBox(width: 20, height: 20, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                              : const Text('Sign In'),
                        ),
                        const SizedBox(height: 16),

                        // Google Sign-In is not available on Windows/Linux desktop
                        if (kIsWeb || !(defaultTargetPlatform == TargetPlatform.windows || defaultTargetPlatform == TargetPlatform.linux)) ...[
                          Row(
                            children: [
                              const Expanded(child: Divider(color: Color(0xFFFFD5B8))),
                              Padding(
                                padding: const EdgeInsets.symmetric(horizontal: 12),
                                child: Text('or', style: TextStyle(color: Colors.grey[400], fontSize: 13)),
                              ),
                              const Expanded(child: Divider(color: Color(0xFFFFD5B8))),
                            ],
                          ),
                          const SizedBox(height: 16),

                          OutlinedButton(
                            onPressed: loading ? null : doGoogleLogin,
                            style: OutlinedButton.styleFrom(
                              backgroundColor: Colors.white,
                              foregroundColor: const Color(0xFF1C1008),
                              side: const BorderSide(color: Color(0xFFFFD5B8), width: 1.5),
                              padding: const EdgeInsets.symmetric(vertical: 14),
                              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                            ),
                            child: Row(
                              mainAxisAlignment: MainAxisAlignment.center,
                              children: [
                                Image.network(
                                  'https://www.gstatic.com/firebasejs/ui/2.0.0/images/auth/google.svg',
                                  width: 20, height: 20,
                                  errorBuilder: (_, __, ___) => const Icon(Icons.g_mobiledata, size: 24, color: Color(0xFFFF6B35)),
                                ),
                                const SizedBox(width: 10),
                                const Text('Continue with Google', style: TextStyle(fontWeight: FontWeight.w600, fontSize: 15)),
                              ],
                            ),
                          ),
                        ],

                        if (error != null) ...[
                          const SizedBox(height: 16),
                          Container(
                            padding: const EdgeInsets.all(12),
                            decoration: BoxDecoration(
                              color: const Color(0xFFFFEBEB),
                              borderRadius: BorderRadius.circular(10),
                              border: Border.all(color: const Color(0xFFFFCCCC)),
                            ),
                            child: Text(error!, style: const TextStyle(color: Color(0xFFE74C3C), fontSize: 13), textAlign: TextAlign.center),
                          ),
                        ],

                        const SizedBox(height: 16),
                        TextButton(
                          onPressed: () => Navigator.push(context, MaterialPageRoute(builder: (_) => SignupPage())),
                          child: RichText(
                            text: const TextSpan(
                              text: "Don't have an account? ",
                              style: TextStyle(color: Color(0xFF7A5C45), fontSize: 13),
                              children: [
                                TextSpan(
                                  text: 'Sign up',
                                  style: TextStyle(color: Color(0xFFFF6B35), fontWeight: FontWeight.w700),
                                ),
                              ],
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                  const SizedBox(height: 24),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}
