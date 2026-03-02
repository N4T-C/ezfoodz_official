import 'package:flutter/material.dart';
import 'auth_service.dart';
import 'restaurants_page.dart';

class SignupPage extends StatefulWidget {
  const SignupPage({super.key});

  @override
  _SignupPageState createState() => _SignupPageState();
}

class _SignupPageState extends State<SignupPage> {
  final emailCtrl = TextEditingController();
  final passCtrl = TextEditingController();
  final nameCtrl = TextEditingController();
  bool loading = false;
  String? error;

  Future<void> doSignup() async {
    if (emailCtrl.text.isEmpty || passCtrl.text.isEmpty || nameCtrl.text.isEmpty) {
      setState(() => error = "Please fill in all fields");
      return;
    }
    setState(() { loading = true; error = null; });
    final result = await AuthService.register(emailCtrl.text.trim(), passCtrl.text, nameCtrl.text.trim());
    setState(() => loading = false);
    if (result["success"]) {
      Navigator.pushAndRemoveUntil(
        context,
        MaterialPageRoute(builder: (_) => RestaurantsPage()),
        (_) => false,
      );
    } else {
      setState(() => error = result["error"]);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFFFFF8F0),
      appBar: AppBar(
        title: const Text('Create Account'),
        leading: IconButton(
          icon: const Icon(Icons.arrow_back_ios_rounded, size: 18),
          onPressed: () => Navigator.pop(context),
        ),
      ),
      body: Center(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(24),
          child: Column(
            children: [
              const Text('🎉', style: TextStyle(fontSize: 48)),
              const SizedBox(height: 12),
              const Text(
                'Join EZFOODZ',
                style: TextStyle(fontSize: 26, fontWeight: FontWeight.w900, color: Color(0xFF1C1008)),
              ),
              const SizedBox(height: 6),
              const Text(
                'Create your account to start ordering',
                style: TextStyle(color: Color(0xFF7A5C45), fontSize: 13),
              ),
              const SizedBox(height: 32),

              Container(
                constraints: const BoxConstraints(maxWidth: 420),
                padding: const EdgeInsets.all(28),
                decoration: BoxDecoration(
                  color: Colors.white,
                  borderRadius: BorderRadius.circular(24),
                  boxShadow: [
                    BoxShadow(
                      color: const Color(0xFFFF6B35).withValues(alpha: 0.12),
                      blurRadius: 30,
                      offset: const Offset(0, 8),
                    ),
                  ],
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    TextField(
                      controller: nameCtrl,
                      textCapitalization: TextCapitalization.words,
                      decoration: const InputDecoration(
                        hintText: 'Your name',
                        prefixIcon: Icon(Icons.person_outline_rounded, color: Color(0xFFB8967A)),
                      ),
                    ),
                    const SizedBox(height: 14),
                    TextField(
                      controller: emailCtrl,
                      keyboardType: TextInputType.emailAddress,
                      decoration: const InputDecoration(
                        hintText: 'College email',
                        prefixIcon: Icon(Icons.email_outlined, color: Color(0xFFB8967A)),
                      ),
                    ),
                    const SizedBox(height: 14),
                    TextField(
                      controller: passCtrl,
                      obscureText: true,
                      decoration: const InputDecoration(
                        hintText: 'Create a password',
                        prefixIcon: Icon(Icons.lock_outline_rounded, color: Color(0xFFB8967A)),
                      ),
                      onSubmitted: (_) => doSignup(),
                    ),
                    const SizedBox(height: 24),

                    ElevatedButton(
                      onPressed: loading ? null : doSignup,
                      child: loading
                          ? const SizedBox(width: 20, height: 20, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                          : const Text('Create Account 🚀'),
                    ),

                    if (error != null) ...[
                      const SizedBox(height: 16),
                      Container(
                        padding: const EdgeInsets.all(12),
                        decoration: BoxDecoration(
                          color: const Color(0xFFFFEBEB),
                          borderRadius: BorderRadius.circular(10),
                          border: Border.all(color: const Color(0xFFFFCCCC)),
                        ),
                        child: Text(
                          error!,
                          style: const TextStyle(color: Color(0xFFE74C3C), fontSize: 13),
                          textAlign: TextAlign.center,
                        ),
                      ),
                    ],
                  ],
                ),
              ),
              const SizedBox(height: 20),
            ],
          ),
        ),
      ),
    );
  }
}
