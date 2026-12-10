import { useState, useEffect } from "react";
import { Table, Button, Modal, Form, Input, Select, Space, message, Popconfirm, Card, Tag, Drawer, Descriptions } from "antd";
import { PlusOutlined, ReloadOutlined, WarningOutlined } from "@ant-design/icons";
import client from "../api/client";

interface DeviceItem {
  id: number;
  name: string;
  type: string;
  code: string;
  model: string | null;
  location: string | null;
  install_date: string | null;
  inspect_due_date: string | null;
  maintain_vendor: string | null;
  contact: string | null;
  owner_id: number | null;
  status: string;
  is_expiring: boolean;
  days_until_due: number | null;
}

interface RecordItem {
  id: number;
  device_id: number;
  type: string;
  content: string | null;
  executor: string | null;
  cost: string | null;
  record_date: string | null;
  created_at: string;
}

const DEVICE_TYPES = [
  { value: "观光车", label: "观光车" },
  { value: "游船", label: "游船" },
  { value: "竹筏", label: "竹筏" },
  { value: "滑道", label: "滑道" },
  { value: "游乐设施", label: "游乐设施" },
  { value: "消防器材", label: "消防器材" },
  { value: "电梯", label: "电梯" },
  { value: "其他", label: "其他" },
];

const DEVICE_STATUSES = [
  { value: "in_use", label: "在用" },
  { value: "stopped", label: "停用" },
  { value: "scrapped", label: "报废" },
];

const RECORD_TYPES = [
  { value: "daily", label: "日常保养" },
  { value: "annual", label: "年检" },
  { value: "repair", label: "维修" },
];

export default function DevicePage() {
  const [devices, setDevices] = useState<DeviceItem[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [editDevice, setEditDevice] = useState<DeviceItem | null>(null);
  const [form] = Form.useForm();
  const [filters, setFilters] = useState<{ type?: string; status?: string; keyword?: string; expiring?: boolean }>({});
  const [expiringDevices, setExpiringDevices] = useState<DeviceItem[]>([]);
  const [recordDrawer, setRecordDrawer] = useState<DeviceItem | null>(null);
  const [records, setRecords] = useState<RecordItem[]>([]);
  const [recordModalOpen, setRecordModalOpen] = useState(false);
  const [recordForm] = Form.useForm();

  const fetchData = async (p = page) => {
    setLoading(true);
    try {
      const params: Record<string, unknown> = { page: p, size: 20, alert_days: 15 };
      if (filters.type) params.device_type = filters.type;
      if (filters.status) params.status = filters.status;
      if (filters.keyword) params.keyword = filters.keyword;
      if (filters.expiring !== undefined) params.expiring = filters.expiring;
      const res = await client.get("/devices", { params });
      setDevices(res.data.data.list);
      setTotal(res.data.data.total);
    } finally {
      setLoading(false);
    }
  };

  const fetchExpiring = async () => {
    const res = await client.get("/devices/expiring", { params: { alert_days: 15 } });
    setExpiringDevices(res.data.data);
  };

  useEffect(() => { fetchData(); fetchExpiring(); }, [page]);

  const openAdd = () => {
    setEditDevice(null);
    form.resetFields();
    form.setFieldsValue({ status: "in_use" });
    setModalOpen(true);
  };

  const openEdit = (record: DeviceItem) => {
    setEditDevice(record);
    form.setFieldsValue(record);
    setModalOpen(true);
  };

  const handleSubmit = async () => {
    const values = await form.validateFields();
    try {
      if (editDevice) {
        await client.put(`/devices/${editDevice.id}`, values);
        message.success("更新成功");
      } else {
        await client.post("/devices", values);
        message.success("新增成功");
      }
      setModalOpen(false);
      fetchData();
      fetchExpiring();
    } catch (e: unknown) {
      const msg = (e as { response?: { data?: { msg?: string } } })?.response?.data?.msg;
      message.error(msg || "操作失败");
    }
  };

  const handleDelete = async (id: number) => {
    await client.delete(`/devices/${id}`);
    message.success("已删除");
    fetchData();
    fetchExpiring();
  };

  const openRecords = async (device: DeviceItem) => {
    setRecordDrawer(device);
    const res = await client.get(`/devices/${device.id}/records`, { params: { page: 1, size: 100 } });
    setRecords(res.data.data.list);
  };

  const openAddRecord = () => {
    if (!recordDrawer) return;
    recordForm.resetFields();
    recordForm.setFieldsValue({ device_id: recordDrawer.id, type: "daily", record_date: new Date().toISOString().slice(0, 10) });
    setRecordModalOpen(true);
  };

  const handleRecordSubmit = async () => {
    const values = await recordForm.validateFields();
    try {
      await client.post("/device-records", values);
      message.success("维保记录已添加");
      setRecordModalOpen(false);
      if (recordDrawer) openRecords(recordDrawer);
      fetchData();
    } catch (e: unknown) {
      const msg = (e as { response?: { data?: { msg?: string } } })?.response?.data?.msg;
      message.error(msg || "操作失败");
    }
  };

  const statusColor: Record<string, string> = { in_use: "green", stopped: "orange", scrapped: "red" };
  const statusLabel: Record<string, string> = { in_use: "在用", stopped: "停用", scrapped: "报废" };

  const columns = [
    { title: "设备名称", dataIndex: "name", key: "name", width: 160 },
    { title: "类型", dataIndex: "type", key: "type", width: 90 },
    { title: "编号", dataIndex: "code", key: "code", width: 140 },
    { title: "型号", dataIndex: "model", key: "model", width: 120 },
    { title: "安装位置", dataIndex: "location", key: "location", width: 140 },
    { title: "年检到期", dataIndex: "inspect_due_date", key: "inspect_due_date", width: 110,
      render: (v: string | null, record: DeviceItem) => {
        if (!v) return <span style={{ color: "#999" }}>未设置</span>;
        if (record.is_expiring) return <Tag color="red">{v}</Tag>;
        return v;
      },
    },
    { title: "状态", dataIndex: "status", key: "status", width: 70,
      render: (v: string) => <Tag color={statusColor[v]}>{statusLabel[v]}</Tag>,
    },
    { title: "操作", key: "action", width: 200, render: (_: unknown, record: DeviceItem) => (
      <Space>
        <Button size="small" onClick={() => openRecords(record)}>维保记录</Button>
        <Button size="small" onClick={() => openEdit(record)}>编辑</Button>
        <Popconfirm title="确认删除？" onConfirm={() => handleDelete(record.id)}>
          <Button size="small" danger>删除</Button>
        </Popconfirm>
      </Space>
    )},
  ];

  return (
    <div>
      {expiringDevices.length > 0 && (
        <Card size="small" style={{ marginBottom: 16, borderColor: "#ff4d4f" }}>
          <Space>
            <WarningOutlined style={{ color: "#ff4d4f", fontSize: 18 }} />
            <span style={{ fontWeight: 600, color: "#ff4d4f" }}>
              {expiringDevices.length} 台设备即将到期（15天内）
            </span>
          </Space>
          <div style={{ marginTop: 8 }}>
            {expiringDevices.map(d => (
              <Tag key={d.id} color="red" style={{ marginBottom: 4 }}>
                {d.name}（{d.code}）- 到期 {d.inspect_due_date}（剩 {d.days_until_due} 天）
              </Tag>
            ))}
          </div>
        </Card>
      )}

      <Card
        title="设备维保台账"
        extra={
          <Space>
            <Button icon={<ReloadOutlined />} onClick={() => { fetchData(); fetchExpiring(); }}>刷新</Button>
            <Button type="primary" icon={<PlusOutlined />} onClick={openAdd}>新增设备</Button>
          </Space>
        }
      >
        <Space style={{ marginBottom: 16 }} wrap>
          <Select
            placeholder="设备类型"
            allowClear
            style={{ width: 130 }}
            options={DEVICE_TYPES}
            onChange={v => { setFilters(f => ({ ...f, type: v })); setPage(1); }}
          />
          <Select
            placeholder="状态"
            allowClear
            style={{ width: 100 }}
            options={DEVICE_STATUSES}
            onChange={v => { setFilters(f => ({ ...f, status: v })); setPage(1); }}
          />
          <Input.Search
            placeholder="搜索名称/编号/型号"
            allowClear
            style={{ width: 220 }}
            onSearch={v => { setFilters(f => ({ ...f, keyword: v })); setPage(1); }}
          />
          <Select
            placeholder="到期筛选"
            allowClear
            style={{ width: 130 }}
            options={[{ value: true, label: "即将到期" }, { value: false, label: "正常" }]}
            onChange={v => { setFilters(f => ({ ...f, expiring: v })); setPage(1); }}
          />
        </Space>

        <Table
          rowKey="id"
          columns={columns}
          dataSource={devices}
          loading={loading}
          pagination={{
            current: page,
            total,
            pageSize: 20,
            onChange: setPage,
            showTotal: t => `共 ${t} 条`,
          }}
        />
      </Card>

      {/* Add/Edit Modal */}
      <Modal
        title={editDevice ? "编辑设备" : "新增设备"}
        open={modalOpen}
        onOk={handleSubmit}
        onCancel={() => setModalOpen(false)}
        width={640}
        destroyOnClose
      >
        <Form form={form} layout="vertical">
          <Form.Item name="name" label="设备名称" rules={[{ required: true }]}>
            <Input placeholder="如：1号观光车" />
          </Form.Item>
          <Form.Item name="type" label="设备类型" rules={[{ required: true }]}>
            <Select options={DEVICE_TYPES} />
          </Form.Item>
          <Form.Item name="code" label="设备编号" rules={[{ required: true }]}>
            <Input placeholder="唯一编号" />
          </Form.Item>
          <Form.Item name="model" label="型号">
            <Input />
          </Form.Item>
          <Form.Item name="location" label="安装位置">
            <Input />
          </Form.Item>
          <Form.Item name="install_date" label="投用日期">
            <Input type="date" />
          </Form.Item>
          <Form.Item name="inspect_due_date" label="年检到期日">
            <Input type="date" />
          </Form.Item>
          <Form.Item name="maintain_vendor" label="维保单位">
            <Input />
          </Form.Item>
          <Form.Item name="contact" label="联系人电话">
            <Input />
          </Form.Item>
          <Form.Item name="status" label="状态">
            <Select options={DEVICE_STATUSES} />
          </Form.Item>
        </Form>
      </Modal>

      {/* Records Drawer */}
      <Drawer
        title={`维保记录 - ${recordDrawer?.name || ""}`}
        open={!!recordDrawer}
        onClose={() => setRecordDrawer(null)}
        width={720}
        extra={<Button type="primary" icon={<PlusOutlined />} onClick={openAddRecord}>添加记录</Button>}
      >
        {recordDrawer && (
          <div>
            <Descriptions column={2} size="small" bordered style={{ marginBottom: 16 }}>
              <Descriptions.Item label="设备编号">{recordDrawer.code}</Descriptions.Item>
              <Descriptions.Item label="型号">{recordDrawer.model || "-"}</Descriptions.Item>
              <Descriptions.Item label="安装位置">{recordDrawer.location || "-"}</Descriptions.Item>
              <Descriptions.Item label="年检到期">{recordDrawer.inspect_due_date || "-"}</Descriptions.Item>
              <Descriptions.Item label="维保单位">{recordDrawer.maintain_vendor || "-"}</Descriptions.Item>
              <Descriptions.Item label="联系人">{recordDrawer.contact || "-"}</Descriptions.Item>
            </Descriptions>
            <Table
              rowKey="id"
              size="small"
              dataSource={records}
              pagination={false}
              columns={[
                { title: "日期", dataIndex: "record_date", key: "record_date", width: 100 },
                { title: "类型", dataIndex: "type", key: "type", width: 80,
                  render: (v: string) => RECORD_TYPES.find(t => t.value === v)?.label || v },
                { title: "内容", dataIndex: "content", key: "content" },
                { title: "执行人", dataIndex: "executor", key: "executor", width: 80 },
                { title: "费用", dataIndex: "cost", key: "cost", width: 80 },
              ]}
            />
          </div>
        )}
      </Drawer>

      {/* Add Record Modal */}
      <Modal
        title="添加维保记录"
        open={recordModalOpen}
        onOk={handleRecordSubmit}
        onCancel={() => setRecordModalOpen(false)}
        width={560}
        destroyOnClose
      >
        <Form form={recordForm} layout="vertical">
          <Form.Item name="device_id" hidden><Input /></Form.Item>
          <Form.Item name="type" label="维保类型" rules={[{ required: true }]}>
            <Select options={RECORD_TYPES} />
          </Form.Item>
          <Form.Item name="record_date" label="日期" rules={[{ required: true }]}>
            <Input type="date" />
          </Form.Item>
          <Form.Item name="executor" label="执行人">
            <Input />
          </Form.Item>
          <Form.Item name="content" label="维保内容">
            <Input.TextArea rows={3} />
          </Form.Item>
          <Form.Item name="cost" label="费用（元）">
            <Input type="number" step="0.01" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}
