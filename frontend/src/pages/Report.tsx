import { useState } from "react";
import { Card, Button, Space, message, Table, Tag, DatePicker, Select, Typography } from "antd";
import { DownloadOutlined, FileExcelOutlined } from "@ant-design/icons";
import client from "../api/client";
import dayjs from "dayjs";

const { RangePicker } = DatePicker;
const { Title } = Typography;

interface ExportTask {
  id: number;
  type: string;
  status: string;
  file_id: string | null;
  created_at: string;
}

const REPORT_TYPES = [
  { value: "inspection", label: "巡检记录表", icon: "📋" },
  { value: "hazard", label: "隐患整改台账", icon: "⚠️" },
  { value: "work_order", label: "工单闭环汇总表", icon: "🔧" },
  { value: "device", label: "设备维保台账", icon: "🔧" },
];

export default function ReportPage() {
  const [selectedType, setSelectedType] = useState<string>("inspection");
  const [dateRange, setDateRange] = useState<[dayjs.Dayjs | null, dayjs.Dayjs | null] | null>(null);
  const [riskLevel, setRiskLevel] = useState<string | undefined>(undefined);
  const [orderStatus, setOrderStatus] = useState<string | undefined>(undefined);
  const [loading, setLoading] = useState(false);
  const [tasks, setTasks] = useState<ExportTask[]>([]);

  const fetchTasks = async () => {
    const res = await client.get("/exports/tasks");
    setTasks(res.data.data);
  };

  const handleExport = async () => {
    setLoading(true);
    try {
      const params: Record<string, unknown> = { type: selectedType };
      if (dateRange && dateRange[0]) params.start_date = dateRange[0].format("YYYY-MM-DD");
      if (dateRange && dateRange[1]) params.end_date = dateRange[1].format("YYYY-MM-DD");
      if (riskLevel) params.risk_level = riskLevel;
      if (orderStatus) params.order_status = orderStatus;

      const res = await client.post("/exports/create", params);
      message.success("导出任务已创建，正在生成...");

      setTimeout(async () => {
        const task = res.data.data;
        if (task.status === "done" && task.file_id) {
          window.open(`/api/v1/exports/download/${task.file_id}`, "_blank");
        }
        fetchTasks();
      }, 2000);
    } catch (e: unknown) {
      const msg = (e as { response?: { data?: { msg?: string } } })?.response?.data?.msg;
      message.error(msg || "导出失败");
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = (fileId: string) => {
    window.open(`/api/v1/exports/download/${fileId}`, "_blank");
  };

  const statusColor: Record<string, string> = { done: "green", processing: "blue", failed: "red", pending: "default" };
  const statusLabel: Record<string, string> = { done: "已完成", processing: "生成中", failed: "失败", pending: "等待中" };

  return (
    <div>
      <Card title="报表台账导出" style={{ marginBottom: 16 }}>
        <Space direction="vertical" style={{ width: "100%" }} size="large">
          <div>
            <Title level={5}>选择报表类型</Title>
            <Space wrap>
              {REPORT_TYPES.map(t => (
                <Button
                  key={t.value}
                  type={selectedType === t.value ? "primary" : "default"}
                  icon={<FileExcelOutlined />}
                  onClick={() => setSelectedType(t.value)}
                  style={{ marginBottom: 8 }}
                >
                  {t.icon} {t.label}
                </Button>
              ))}
            </Space>
          </div>

          <div>
            <Title level={5}>筛选条件</Title>
            <Space wrap>
              <RangePicker
                value={dateRange}
                onChange={v => setDateRange(v as [dayjs.Dayjs | null, dayjs.Dayjs | null] | null)}
                placeholder={["开始日期", "结束日期"]}
              />
              {(selectedType === "hazard") && (
                <Select
                  placeholder="风险等级"
                  allowClear
                  style={{ width: 120 }}
                  value={riskLevel}
                  onChange={v => setRiskLevel(v)}
                  options={[
                    { value: "general", label: "一般" },
                    { value: "major", label: "较大" },
                    { value: "critical", label: "重大" },
                  ]}
                />
              )}
              {(selectedType === "work_order") && (
                <Select
                  placeholder="工单状态"
                  allowClear
                  style={{ width: 120 }}
                  value={orderStatus}
                  onChange={v => setOrderStatus(v)}
                  options={[
                    { value: "pending", label: "待处理" },
                    { value: "repairing", label: "维修中" },
                    { value: "reviewing", label: "待验收" },
                    { value: "closed", label: "已关闭" },
                    { value: "cancelled", label: "已取消" },
                  ]}
                />
              )}
              <Button type="primary" icon={<DownloadOutlined />} onClick={handleExport} loading={loading}>
                导出 Excel
              </Button>
            </Space>
          </div>
        </Space>
      </Card>

      <Card title="导出记录" extra={<Button onClick={fetchTasks}>刷新</Button>}>
        <Table
          rowKey="id"
          dataSource={tasks}
          pagination={false}
          columns={[
            { title: "报表类型", dataIndex: "type", key: "type", width: 140,
              render: (v: string) => REPORT_TYPES.find(t => t.value === v)?.label || v },
            { title: "状态", dataIndex: "status", key: "status", width: 100,
              render: (v: string) => <Tag color={statusColor[v]}>{statusLabel[v]}</Tag> },
            { title: "创建时间", dataIndex: "created_at", key: "created_at", width: 180,
              render: (v: string) => new Date(v).toLocaleString("zh-CN") },
            { title: "操作", key: "action", width: 100,
              render: (_: unknown, record: ExportTask) =>
                record.status === "done" && record.file_id ? (
                  <Button size="small" type="link" icon={<DownloadOutlined />} onClick={() => handleDownload(record.file_id!)}>
                    下载
                  </Button>
                ) : null },
          ]}
        />
      </Card>
    </div>
  );
}
