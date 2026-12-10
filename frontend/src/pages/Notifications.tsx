import { useState, useEffect } from "react";
import { Card, List, Button, Tag, Space, message, Badge, Empty } from "antd";
import { BellOutlined, CheckOutlined, DeleteOutlined } from "@ant-design/icons";
import client from "../api/client";

interface NotifItem {
  id: number;
  type: string;
  title: string;
  content: string | null;
  biz_type: string | null;
  biz_id: string | null;
  is_read: boolean;
  created_at: string;
}

const TYPE_MAP: Record<string, { label: string; color: string }> = {
  work_order_dispatch: { label: "新工单", color: "blue" },
  work_order_rejected: { label: "工单驳回", color: "orange" },
  work_order_completed: { label: "工单完成", color: "green" },
  device_expiring: { label: "设备到期", color: "red" },
  hazard_created: { label: "新隐患", color: "volcano" },
};

export default function Notifications() {
  const [items, setItems] = useState<NotifItem[]>([]);
  const [unread, setUnread] = useState(0);
  const [loading, setLoading] = useState(false);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [listRes, summaryRes] = await Promise.all([
        client.get("/notifications", { params: { page: 1, size: 50 } }),
        client.get("/notifications/summary"),
      ]);
      setItems(listRes.data.data.list);
      setUnread(summaryRes.data.data.unread);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchData(); }, []);

  const handleRead = async (id: number) => {
    await client.post(`/notifications/${id}/read`);
    fetchData();
  };

  const handleReadAll = async () => {
    await client.post("/notifications/read-all");
    message.success("已全部标记为已读");
    fetchData();
  };

  const handleDelete = async (id: number) => {
    await client.delete(`/notifications/${id}`);
    fetchData();
  };

  return (
    <Card
      title={
        <Space>
          <BellOutlined />
          消息中心
          {unread > 0 && <Badge count={unread} />}
        </Space>
      }
      extra={
        <Space>
          {unread > 0 && (
            <Button icon={<CheckOutlined />} onClick={handleReadAll}>全部已读</Button>
          )}
          <Button onClick={fetchData}>刷新</Button>
        </Space>
      }
    >
      {items.length === 0 ? (
        <Empty description="暂无消息" />
      ) : (
        <List
          loading={loading}
          dataSource={items}
          renderItem={(item) => {
            const typeInfo = TYPE_MAP[item.type] || { label: item.type, color: "default" };
            return (
              <List.Item
                actions={[
                  !item.is_read && (
                    <Button size="small" type="link" onClick={() => handleRead(item.id)}>标为已读</Button>
                  ),
                  <Button size="small" type="link" danger icon={<DeleteOutlined />} onClick={() => handleDelete(item.id)} />,
                ].filter(Boolean)}
              >
                <List.Item.Meta
                  avatar={
                    <Badge dot={!item.is_read} offset={[-4, 4]}>
                      <BellOutlined style={{ fontSize: 20, color: item.is_read ? "#999" : "#1677ff" }} />
                    </Badge>
                  }
                  title={
                    <Space>
                      <span style={{ fontWeight: item.is_read ? 400 : 600 }}>{item.title}</span>
                      <Tag color={typeInfo.color}>{typeInfo.label}</Tag>
                    </Space>
                  }
                  description={
                    <div>
                      {item.content && <div style={{ color: "#666", marginBottom: 4 }}>{item.content}</div>}
                      <span style={{ color: "#999", fontSize: 12 }}>{new Date(item.created_at).toLocaleString("zh-CN")}</span>
                    </div>
                  }
                />
              </List.Item>
            );
          }}
        />
      )}
    </Card>
  );
}
