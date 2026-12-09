import { useState, useEffect } from "react";
import { Table, Button, Modal, Form, Input, Select, Space, message, Popconfirm, Card, Tag } from "antd";
import { PlusOutlined, ReloadOutlined } from "@ant-design/icons";
import client from "../api/client";

interface CategoryItem {
  id: number;
  name: string;
  is_builtin: boolean;
}

interface PointItem {
  id: number;
  category_id: number;
  name: string;
  address: string | null;
  lng: string | null;
  lat: string | null;
  cycle_type: string;
  risk_level: string;
  status: string;
  category_name: string | null;
  last_inspected_at: string | null;
}

const CYCLE_TYPES = [
  { value: "daily", label: "每日" },
  { value: "weekly", label: "每周" },
  { value: "monthly", label: "每月" },
  { value: "quarterly", label: "每季度" },
];

const RISK_LEVELS = [
  { value: "general", label: "一般" },
  { value: "major", label: "较大" },
  { value: "critical", label: "重大" },
];

export default function PointsPage() {
  const [categories, setCategories] = useState<CategoryItem[]>([]);
  const [points, setPoints] = useState<PointItem[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [editPoint, setEditPoint] = useState<PointItem | null>(null);
  const [form] = Form.useForm();

  const fetchData = async (p = page) => {
    setLoading(true);
    try {
      const [catRes, ptRes] = await Promise.all([
        client.get(`/point-categories`),
        client.get(`/points`, { params: { page: p, size: 20 } }),
      ]);
      setCategories(catRes.data.data);
      setPoints(ptRes.data.data.list);
      setTotal(ptRes.data.data.total);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchData(); }, [page]);

  const openAdd = () => {
    setEditPoint(null);
    form.resetFields();
    form.setFieldsValue({ cycle_type: "daily", risk_level: "general" });
    setModalOpen(true);
  };

  const openEdit = (record: PointItem) => {
    setEditPoint(record);
    form.setFieldsValue(record);
    setModalOpen(true);
  };

  const handleSubmit = async () => {
    const values = await form.validateFields();
    if (editPoint) {
      await client.put(`/points/${editPoint.id}`, values);
      message.success("更新成功");
    } else {
      await client.post(`/points`, values);
      message.success("新增成功");
    }
    setModalOpen(false);
    fetchData();
  };

  const handleDelete = async (id: number) => {
    await client.delete(`/points/${id}`);
    message.success("已停用");
    fetchData();
  };

  const columns = [
    { title: "ID", dataIndex: "id", width: 60 },
    { title: "点位名称", dataIndex: "name" },
    { title: "分类", dataIndex: "category_name", render: (v: string | null) => v || "-" },
    { title: "巡检周期", dataIndex: "cycle_type", render: (v: string) => CYCLE_TYPES.find((c) => c.value === v)?.label || v },
    {
      title: "风险等级", dataIndex: "risk_level",
      render: (v: string) => {
        const colors: Record<string, string> = { general: "blue", major: "orange", critical: "red" };
        const labels: Record<string, string> = { general: "一般", major: "较大", critical: "重大" };
        return <Tag color={colors[v]}>{labels[v] || v}</Tag>;
      },
    },
    { title: "状态", dataIndex: "status", render: (v: string) => v === "active" ? <Tag color="green">启用</Tag> : <Tag>停用</Tag> },
    { title: "最近巡检", dataIndex: "last_inspected_at", render: (v: string | null) => v?.slice(0, 16) || "-" },
    {
      title: "操作", key: "action", width: 160,
      render: (_: unknown, record: PointItem) => (
        <Space>
          <Button size="small" onClick={() => openEdit(record)}>编辑</Button>
          <Popconfirm title="确认停用？" onConfirm={() => handleDelete(record.id)}>
            <Button size="small" danger>停用</Button>
          </Popconfirm>
        </Space>
      ),
    },
  ];

  return (
    <div>
      <Card title="点位分类" size="small" style={{ marginBottom: 16 }}>
        <Space wrap>
          {categories.map((c) => (
            <Tag key={c.id} color={c.is_builtin ? "geekblue" : "default"}>{c.name}</Tag>
          ))}
        </Space>
      </Card>
      <div style={{ marginBottom: 16, display: "flex", justifyContent: "space-between" }}>
        <Button icon={<ReloadOutlined />} onClick={() => fetchData()}>刷新</Button>
        <Button type="primary" icon={<PlusOutlined />} onClick={openAdd}>新增点位</Button>
      </div>
      <Table
        rowKey="id"
        columns={columns}
        dataSource={points}
        loading={loading}
        pagination={{ current: page, total, pageSize: 20, onChange: setPage }}
      />
      <Modal
        title={editPoint ? "编辑点位" : "新增点位"}
        open={modalOpen}
        onOk={handleSubmit}
        onCancel={() => setModalOpen(false)}
        width={560}
      >
        <Form form={form} layout="vertical">
          <Form.Item name="category_id" label="点位分类" rules={[{ required: true }]}>
            <Select options={categories.map((c) => ({ value: c.id, label: c.name }))} />
          </Form.Item>
          <Form.Item name="name" label="点位名称" rules={[{ required: true, max: 256 }]}>
            <Input />
          </Form.Item>
          <Form.Item name="address" label="详细位置">
            <Input />
          </Form.Item>
          <Space style={{ width: "100%" }}>
            <Form.Item name="lng" label="经度" style={{ width: "50%" }}>
              <Input placeholder="如 116.397428" />
            </Form.Item>
            <Form.Item name="lat" label="纬度" style={{ width: "50%" }}>
              <Input placeholder="如 39.90923" />
            </Form.Item>
          </Space>
          <Form.Item name="cycle_type" label="巡检周期" rules={[{ required: true }]}>
            <Select options={CYCLE_TYPES} />
          </Form.Item>
          <Form.Item name="risk_level" label="默认风险等级" rules={[{ required: true }]}>
            <Select options={RISK_LEVELS} />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}
