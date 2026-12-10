import { useState, useEffect } from "react";
import { Table, Button, Modal, Form, Input, Select, message, Tag } from "antd";
import { PlusOutlined } from "@ant-design/icons";
import client from "../api/client";

interface HazardItem {
  id: number;
  code: string;
  point_name: string | null;
  category: string;
  risk_level: string;
  description: string;
  created_at: string;
  work_order_code: string | null;
}

const RISK_COLORS: Record<string, string> = { general: "blue", major: "orange", critical: "red" };
const RISK_LABELS: Record<string, string> = { general: "一般", major: "较大", critical: "重大" };

export default function HazardsPage() {
  const [hazards, setHazards] = useState<HazardItem[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [form] = Form.useForm();

  const fetchData = async (p = page) => {
    setLoading(true);
    try {
      const res = await client.get(`/hazards`, { params: { page: p, size: 20 } });
      setHazards(res.data.data.list);
      setTotal(res.data.data.total);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchData(); }, [page]);

  const handleSubmit = async () => {
    const values = await form.validateFields();
    await client.post(`/hazards`, values);
    message.success("隐患已上报，工单已自动创建");
    setModalOpen(false);
    fetchData();
  };

  const columns = [
    { title: "隐患编号", dataIndex: "code", width: 160 },
    { title: "点位", dataIndex: "point_name", render: (v: string | null) => v || "-" },
    { title: "分类", dataIndex: "category" },
    {
      title: "风险等级", dataIndex: "risk_level",
      render: (v: string) => <Tag color={RISK_COLORS[v]}>{RISK_LABELS[v] || v}</Tag>,
    },
    { title: "描述", dataIndex: "description", ellipsis: true },
    { title: "工单号", dataIndex: "work_order_code", render: (v: string | null) => v || "-" },
    { title: "上报时间", dataIndex: "created_at", render: (v: string) => v?.slice(0, 16) },
  ];

  return (
    <div>
      <div style={{ marginBottom: 16, display: "flex", justifyContent: "flex-end" }}>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => { form.resetFields(); setModalOpen(true); }}>
          上报隐患
        </Button>
      </div>
      <Table
        rowKey="id"
        columns={columns}
        dataSource={hazards}
        loading={loading}
        pagination={{ current: page, total, pageSize: 20, onChange: setPage }}
      />
      <Modal title="上报隐患" open={modalOpen} onOk={handleSubmit} onCancel={() => setModalOpen(false)} width={560}>
        <Form form={form} layout="vertical">
          <Form.Item name="point_id" label="点位ID" rules={[{ required: true }]}>
            <Input type="number" placeholder="输入点位ID" />
          </Form.Item>
          <Form.Item name="category" label="隐患分类" rules={[{ required: true }]}>
            <Select options={[
              { value: "设施破损", label: "设施破损" },
              { value: "消防缺失", label: "消防缺失" },
              { value: "边坡隐患", label: "边坡隐患" },
              { value: "卫生", label: "卫生" },
              { value: "其他", label: "其他" },
            ]} />
          </Form.Item>
          <Form.Item name="risk_level" label="风险等级" rules={[{ required: true }]}>
            <Select options={[
              { value: "general", label: "一般" },
              { value: "major", label: "较大" },
              { value: "critical", label: "重大" },
            ]} />
          </Form.Item>
          <Form.Item name="description" label="隐患描述（至少5字）" rules={[{ required: true, min: 5 }]}>
            <Input.TextArea rows={3} />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}
