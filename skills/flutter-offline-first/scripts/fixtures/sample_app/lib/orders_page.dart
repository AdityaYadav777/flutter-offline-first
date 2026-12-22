import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';

class OrdersPage extends StatelessWidget {
  const OrdersPage({super.key});

  Future<List<dynamic>> _loadOrders() async {
    final prefs = await SharedPreferences.getInstance();
    final token = prefs.getString('accessToken');
    final dio = Dio();
    final response = await dio.get(
      'https://example.test/orders',
      options: Options(headers: {'Authorization': 'Bearer $token'}),
    );
    return response.data as List<dynamic>;
  }

  @override
  Widget build(BuildContext context) {
    return FutureBuilder<List<dynamic>>(
      future: _loadOrders(),
      builder: (context, snapshot) {
        if (!snapshot.hasData) {
          return const CircularProgressIndicator();
        }
        return ListView(
          children: [
            for (final order in snapshot.data!) Text('$order'),
          ],
        );
      },
    );
  }
}
