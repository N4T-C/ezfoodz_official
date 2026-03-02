import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import 'api_config.dart';
import 'auth_service.dart';
import 'order_status_page.dart';

class CartPage extends StatefulWidget {
  final List items;
  final Map<int, int> qty;
  final int restaurantId;
  final String restaurantName;
  const CartPage(this.items, this.qty, this.restaurantId, this.restaurantName, {super.key});

  @override
  _CartPageState createState() => _CartPageState();
}

class _CartPageState extends State<CartPage> {
  bool loading = false;
  String? error;

  List get cartItems => widget.items.where((i) => (widget.qty[i['id']] ?? 0) > 0).toList();

  double get total {
    double t = 0;
    for (var i in cartItems) {
      t += (widget.qty[i['id']] ?? 0) * (i['price'] as num);
    }
    return t;
  }

  Future<void> placeOrder() async {
    setState(() { loading = true; error = null; });

    final orderItems = cartItems.map((i) => {
      "item_id": i['id'],
      "quantity": widget.qty[i['id']],
    }).toList();

    try {
      final r = await http.post(
        Uri.parse("${ApiConfig.baseUrl}/orders"),
        headers: AuthService.authHeaders(),
        body: jsonEncode({
          "restaurant_id": widget.restaurantId,
          "items": orderItems,
        }),
      );

      setState(() => loading = false);

      if (r.statusCode == 200) {
        final data = jsonDecode(r.body);
        Navigator.pushAndRemoveUntil(
          context,
          MaterialPageRoute(
            builder: (_) => OrderStatusPage(
              orderId: data['order_id'],
              secretCode: data['secret_code'],
              restaurantName: widget.restaurantName,
            ),
          ),
          (route) => route.isFirst,
        );
      } else {
        final err = jsonDecode(r.body);
        setState(() => error = err['detail'] ?? 'Failed to place order');
      }
    } catch (e) {
      setState(() { loading = false; error = 'Connection failed. Is the server running?'; });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Your Cart 🛒')),
      body: cartItems.isEmpty
          ? const Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Text('🛒', style: TextStyle(fontSize: 56)),
                  SizedBox(height: 14),
                  Text('Your cart is empty', style: TextStyle(color: Color(0xFF7A5C45), fontSize: 16, fontWeight: FontWeight.w600)),
                ],
              ),
            )
          : Column(
              children: [
                Expanded(
                  child: ListView.builder(
                    padding: const EdgeInsets.all(16),
                    itemCount: cartItems.length,
                    itemBuilder: (_, i) {
                      final item = cartItems[i];
                      final q = widget.qty[item['id']] ?? 1;
                      final subtotal = q * (item['price'] as num);
                      return Container(
                        margin: const EdgeInsets.only(bottom: 10),
                        padding: const EdgeInsets.all(16),
                        decoration: BoxDecoration(
                          color: Colors.white,
                          borderRadius: BorderRadius.circular(14),
                          border: Border.all(color: const Color(0xFFFFD5B8)),
                          boxShadow: [
                            BoxShadow(
                              color: const Color(0xFFFF6B35).withValues(alpha: 0.07),
                              blurRadius: 10,
                              offset: const Offset(0, 3),
                            ),
                          ],
                        ),
                        child: Row(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            Expanded(
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(item['name'], style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 15, color: Color(0xFF1C1008))),
                                  const SizedBox(height: 4),
                                  Text('₹${item['price']} × $q', style: const TextStyle(color: Color(0xFF7A5C45), fontSize: 13)),
                                ],
                              ),
                            ),
                            Text(
                              '₹${subtotal.toStringAsFixed(0)}',
                              style: const TextStyle(color: Color(0xFFFF6B35), fontWeight: FontWeight.w800, fontSize: 16),
                            ),
                          ],
                        ),
                      );
                    },
                  ),
                ),

                // Bottom bar
                Container(
                  padding: const EdgeInsets.all(20),
                  decoration: BoxDecoration(
                    color: Colors.white,
                    border: const Border(top: BorderSide(color: Color(0xFFFFD5B8))),
                    boxShadow: [
                      BoxShadow(
                        color: const Color(0xFFFF6B35).withValues(alpha: 0.1),
                        blurRadius: 20,
                        offset: const Offset(0, -4),
                      ),
                    ],
                  ),
                  child: Column(
                    children: [
                      Row(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: [
                          const Text('Total', style: TextStyle(fontSize: 18, fontWeight: FontWeight.w700, color: Color(0xFF1C1008))),
                          Text(
                            '₹${total.toStringAsFixed(0)}',
                            style: const TextStyle(fontSize: 24, fontWeight: FontWeight.w900, color: Color(0xFF27AE60)),
                          ),
                        ],
                      ),
                      const SizedBox(height: 16),
                      if (error != null)
                        Padding(
                          padding: const EdgeInsets.only(bottom: 12),
                          child: Container(
                            padding: const EdgeInsets.all(10),
                            decoration: BoxDecoration(
                              color: const Color(0xFFFFEBEB),
                              borderRadius: BorderRadius.circular(8),
                            ),
                            child: Text(error!, style: const TextStyle(color: Color(0xFFE74C3C), fontSize: 13)),
                          ),
                        ),
                      SizedBox(
                        width: double.infinity,
                        child: ElevatedButton(
                          onPressed: loading ? null : placeOrder,
                          style: ElevatedButton.styleFrom(
                            backgroundColor: const Color(0xFF27AE60),
                            foregroundColor: Colors.white,
                            padding: const EdgeInsets.symmetric(vertical: 16),
                            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
                          ),
                          child: loading
                              ? const SizedBox(width: 20, height: 20, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                              : const Row(
                                  mainAxisAlignment: MainAxisAlignment.center,
                                  children: [
                                    Icon(Icons.check_circle_outline, color: Colors.white),
                                    SizedBox(width: 8),
                                    Text('Place Order', style: TextStyle(fontWeight: FontWeight.w800, fontSize: 16)),
                                  ],
                                ),
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
    );
  }
}
