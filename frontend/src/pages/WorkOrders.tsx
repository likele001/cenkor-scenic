import { useState, useEffect } from "react";
import { Table, Button, Modal, Form, Input, InputNumber, Select, Space, message, Tag, Timeline } from "antd";
import client from "../api/client";

interface OrderItem {
  id: number;
  code: string;
  status: string;
  assignee_ids: number[];
  deadline: string | null;
  overdue_flag: boolean;
  hazard: { code: string; description: string; risk_level: string; point_name: string | null } | null;
  repair: { solution: string; materials: string; cost: string; remark: string } | null;
}

interface LogItem {
  id: number;
  from_status: string | null;
  to_status: string;
  remark: string | null;
  created_at: string;
}

const STATUS_MAP: Record<string, { color: string; label: string }> = {
  pending: { color: "default", label: "待派单" },
  repairing: { color: "processing", label: "维修中" },
  reviewing: { color: "warning", label: "待复核" },
  closed: { color: "success", label: "已闭环" },
  cancelled: { color: "error", label: "已作废" },
};

export default function WorkOrdersPage() {
  const [orders, setOrders] = useState<OrderItem[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(false);
  const [dispatchModal, setDispatchModal] = useState<OrderItem | null>(null);
  const [reviewModal, setReviewModal] = useState<OrderItem | null>(null);
  const [logsModal, setLogsModal] = useState<OrderItem | null>(null);
  const [logs, setLogs] = useState<LogItem[]>([]);
  const [dispatchForm] = Form.useForm();
  const [reviewForm] = Form.useForm();

  const fetchData = async (p = page) => {
    setLoading(true);
    try {
      const res = await client.get(`/work-orders`, { params: { page: p, size: 20 } });
      setOrders(res.data.data.list);
      setTotal(res.data.data.total);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchData(); }, [page]);

  const handleDispatch = async () => {
    const values = await dispatchForm.validateFields();
    await client.post(`/work-orders/${dispatchModal!.id}/dispatch`, values);
    message.success("派单成功");
    setDispatchModal(null);
    fetchData();
  };

  const handleReview = async () => {
    const values = await reviewForm.validateFields();
    await client.post(`/work-orders/${reviewModal!.id}/review`, { pass: values.pass, remark: values.remark });
    message.success("复核完成");
    setReviewModal(null);
    fetchData();
  };

  const viewLogs = async (order: OrderItem) => {
    setLogsModal(order);
    const res = await client.get(`/work-orders/${order.id}/logs`);
    setLogs(res.data.data);
  };

  const columns = [
    { title: "工单号", dataIndex: "code", width: 160 },
    {
      title: "状态", dataIndex: "status",
      render: (v: string) => <Tag color={STATUS_MAP[v]?.color}>{STATUS_MAP[v]?.label || v}</Tag>,
    },
    { title: "隐患", render: (_: unknown, r: OrderItem) => r.hazard ? `${r.hazard.code} ${r.hazard.description.slice(0, 20)}` : "-" },
    { title: "截止时间", dataIndex: "deadline", render: (v: string | null) => v?.slice(0, 16) || "-" },
    {
      title: "逾期", dataIndex: "overdue_flag",
      render: (v: boolean) => v ? <Tag color="red">逾期</Tag> : null,
    },
    {
      title: "操作", key: "action", width: 240,
      render: (_: unknown, r: OrderItem) => (
        <Space>
          {r.status === "pending" && <Button size="small" type="primary" onClick={() => { dispatchForm.resetFields(); setDispatchModal(r); }}>派单</Button>}
          {r.status === "reviewing" && <Button size="small" type="primary" onClick={() => { reviewForm.resetFields(); setReviewModal(r); }}>复核</Button>}
          <Button size="small" onClick={() => viewLogs(r)}>流转记录</Button>
        </Space>
      ),
    },
  ];

  return (
    <div>
      <Table
        rowKey="id"
        columns={columns}
        dataSource={orders}
        loading={loading}
        pagination={{ current: page, total, pageSize: 20, onChange: setPage }}
      />
      <Modal title="派单" open={!!dispatchModal} onOk={handleDispatch} onCancel={() => setDispatchModal(null)}>
        <Form form={dispatchForm} layout="vertical">
          <Form.Item name="assignee_ids" label="维修人员ID（多个用逗号）" rules={[{ required: true }]}>
            <Input placeholder="如: 2,3" />
          </Form.Item>
          <Form.Item name="deadline_hours" label="完成时限（小时）" initialValue={24}>
            <InputNumber min={1} max={720} style={{ width: "100%" }} />
          </Form.Item>
          <Form.Item name="remark" label="派单备注">
            <Input />
          </Form.Item>
        </Form>
      </Modal>
      <Modal title="复核" open={!!reviewModal} onOk={handleReview} onCancel={() => setReviewModal(null)}>
        <Form form={reviewForm} layout="vertical">
          <Form.Item name="pass" label="复核结果" rules={[{ required: true }]}>
            <Select options={[{ value: true, label: "通过（闭环）" }, { value: false, label: "驳回（退回维修）" }]} />
          </Form.Item>
          <Form.Item name="remark" label="备注（驳回时必填）">
            <Input.TextArea rows={2} />
          </Form.Item>
        </Form>
      </Modal>
      <Modal title="工单流转记录" open={!!logsModal} onCancel={() => setLogsModal(null)} footer={null} width={600}>
        <Timeline
          items={logs.map((l) => ({
            color: l.to_status === "closed" ? "green" : l.to_status === "cancelled" ? "red" : "blue",
            children: (
              <div>
                <Tag>{STATUS_MAP[l.to_status]?.label || l.to_status}</Tag>
                <span style={{ marginLeft: 8, color: "#999" }}>{l.created_at?.slice(0, 16)}</span>
                {l.remark && <div style={{ marginTop: 4 }}>{l.remark}</div>}
              </div>
            ),
          }))}
        />
      </Modal>
    </div>
  );
}
