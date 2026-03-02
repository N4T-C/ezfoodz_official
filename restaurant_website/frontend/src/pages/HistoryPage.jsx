import { useState, useEffect, useCallback } from 'react';
import TopBar from '../components/TopBar';
import { ordersApi } from '../api';
import { useAuth } from '../context/AuthContext';

function formatTime(ts) {
    if (!ts) return '';
    const d = new Date(ts + 'Z');
    return d.toLocaleString('en-IN', { day: '2-digit', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' });
}

export default function HistoryPage() {
    const { restaurant } = useAuth();
    const [orders, setOrders] = useState([]);
    const [loading, setLoading] = useState(true);

    const load = useCallback(async () => {
        if (!restaurant?.id) return;
        try {
            const res = await ordersApi.getHistory(restaurant.id);
            setOrders(res.data.orders);
        } catch { /* silent */ }
        finally { setLoading(false); }
    }, [restaurant?.id]);

    useEffect(() => { load(); }, [load]);

    const total = orders.reduce((s, o) => s + o.total, 0);

    return (
        <>
            <TopBar title="Order History" />
            <div className="page-content">
                <div className="page-header">
                    <div>
                        <h2>Completed Orders ({orders.length})</h2>
                        {orders.length > 0 && (
                            <p style={{ fontSize: 14, color: 'var(--text-secondary)', marginTop: 4 }}>
                                Total Revenue: <strong style={{ color: 'var(--accent-green)' }}>₹{total.toFixed(0)}</strong>
                            </p>
                        )}
                    </div>
                </div>

                {loading ? <div className="loading-center"><div className="spinner" /></div> :
                    orders.length === 0 ? (
                        <div className="empty-state">
                            <div style={{ fontSize: 48 }}>📋</div>
                            <h3>No order history yet</h3>
                            <p>Completed orders will appear here</p>
                        </div>
                    ) : orders.map(order => (
                        <div key={order.id} className="order-card" style={{ opacity: 0.85 }}>
                            <div className="order-header">
                                <span className="order-code" style={{ fontSize: 18 }}>{order.secret_code}</span>
                                <span className="order-status-badge status-given">✓ COMPLETED</span>
                            </div>
                            <ul className="order-items-list">
                                {order.items.map((item, i) => (
                                    <li key={i}>
                                        <span>{item.item_name} × {item.quantity}</span>
                                        <span>₹{(item.price * item.quantity).toFixed(0)}</span>
                                    </li>
                                ))}
                            </ul>
                            <div className="order-footer">
                                <span className="order-total">₹{order.total.toFixed(0)}</span>
                                <span className="order-time">🕐 {formatTime(order.created_at)}</span>
                            </div>
                        </div>
                    ))}
            </div>
        </>
    );
}
