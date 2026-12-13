import { useState, useEffect } from "react";
import { Row, Col, Card, Empty, Progress } from "antd";
import {
  ScanOutlined,
  WarningOutlined,
  ToolOutlined,
  CameraOutlined,
  EnvironmentOutlined,
} from "@ant-design/icons";
import { extClient } from "../api/client";
import { useCountUp } from "../hooks/useCountUp";

interface DashboardStats {
  inspection: { total: number; today: number; last_30_days: number };
  hazard: { total: number; pending: number; last_30_days: number };
  work_order: { total: number; pending: number; overdue: number; closed: number };
  device: { total: number; in_use: number; expiring: number };
  point_total: number;
}

const d = (ms: number) => ({ "--d": `${ms}ms` }) as React.CSSProperties;

function AnimatedNumber({ value }: { value: number }) {
  const shown = useCountUp(value);
  return <span className="tnum">{shown}</span>;
}

function StatCard(props: {
  label: string;
  value: number;
  icon: React.ReactNode;
  accent: string;
  accentSoft: string;
  unit: string;
  sub: React.ReactNode;
  delay: number;
}) {
  return (
    <div
      className="stat-card rise"
      style={{ ...d(props.delay), "--accent": props.accent, "--accent-soft": props.accentSoft } as React.CSSProperties}
    >
      <div className="stat-label">
        {props.icon}
        {props.label}
      </div>
      <div className="stat-number">
        <AnimatedNumber value={props.value} />
        <span className="stat-unit">{props.unit}</span>
      </div>
      <div className="stat-sub">{props.sub}</div>
    </div>
  );
}

function StatSkeleton() {
  return (
    <div className="stat-skeleton" aria-hidden="true">
      <div className="skeleton" style={{ width: "42%", height: 13 }} />
      <div className="skeleton" style={{ width: "30%", height: 32, marginTop: 16 }} />
      <div className="skeleton" style={{ width: "66%", height: 11 }} />
    </div>
  );
}

function DashboardSkeleton() {
  return (
    <div>
      <Row gutter={[16, 16]}>
        {[0, 1, 2, 3].map((i) => (
          <Col xs={24} sm={12} xl={6} key={i}><StatSkeleton /></Col>
        ))}
      </Row>
      <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
        <Col xs={24} lg={8}><StatSkeleton /></Col>
        <Col xs={24} lg={16}>
          <div className="stat-skeleton" style={{ height: 190 }} aria-hidden="true">
            <div className="skeleton" style={{ width: "28%", height: 13 }} />
            <div className="skeleton" style={{ width: "100%", height: 8, marginTop: 28 }} />
            <div className="skeleton" style={{ width: "100%", height: 8, marginTop: 26 }} />
            <div className="skeleton" style={{ width: "60%", height: 8, marginTop: 26 }} />
          </div>
        </Col>
      </Row>
    </div>
  );
}

export default function DashboardPage() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    extClient
      .get("/statistics_dashboard/dashboard/stats")
      .then((res) => setStats(res.data?.data ?? null))
      .catch(() => setStats(null))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <DashboardSkeleton />;

  if (!stats) {
    return (
      <Card>
        <Empty description="暂无统计数据，请确认统计看板扩展已启用" />
      </Card>
    );
  }

  const inspectionRate = stats.inspection.total > 0 ? Math.min(100, Math.round((stats.inspection.last_30_days / 30) * 100)) : 0;
  const closeRate = stats.work_order.total > 0 ? Math.round((stats.work_order.closed / stats.work_order.total) * 100) : 0;

  return (
    <div>
      <Row gutter={[16, 16]}>
        <Col xs={24} sm={12} xl={6}>
          <StatCard
            label="巡检总数"
            value={stats.inspection.total}
            icon={<ScanOutlined />}
            accent="#2a5f4c"
            accentSoft="rgba(42,95,76,.06)"
            unit="次"
            delay={0}
            sub={<>
              今日 <b className="tnum">{stats.inspection.today}</b> 次 · 近 30 天 <b className="tnum">{stats.inspection.last_30_days}</b> 次
            </>}
          />
        </Col>
        <Col xs={24} sm={12} xl={6}>
          <StatCard
            label="隐患总数"
            value={stats.hazard.total}
            icon={<WarningOutlined />}
            accent="#c08a3e"
            accentSoft="rgba(192,138,62,.07)"
            unit="条"
            delay={60}
            sub={<>
              待处理 <b className="tnum">{stats.hazard.pending}</b> 条 · 近 30 天 <b className="tnum">{stats.hazard.last_30_days}</b> 条
            </>}
          />
        </Col>
        <Col xs={24} sm={12} xl={6}>
          <StatCard
            label="工单总数"
            value={stats.work_order.total}
            icon={<ToolOutlined />}
            accent="#35795f"
            accentSoft="rgba(53,121,95,.06)"
            unit="张"
            delay={120}
            sub={<>
              处理中 <b className="tnum">{stats.work_order.pending}</b> · 超期 <b className="tnum">{stats.work_order.overdue}</b> · 已关闭 <b className="tnum">{stats.work_order.closed}</b>
            </>}
          />
        </Col>
        <Col xs={24} sm={12} xl={6}>
          <StatCard
            label="设备总数"
            value={stats.device.total}
            icon={<CameraOutlined />}
            accent="#a5503c"
            accentSoft="rgba(165,80,60,.06)"
            unit="台"
            delay={180}
            sub={<>
              在用 <b className="tnum">{stats.device.in_use}</b> · 即将到期 <b className="tnum">{stats.device.expiring}</b>
            </>}
          />
        </Col>
      </Row>

      <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
        <Col xs={24} lg={8}>
          <div className="stat-card rise" style={{ ...d(240) } as React.CSSProperties}>
            <div className="stat-label"><EnvironmentOutlined style={{ color: "#2a5f4c" }} />点位总数</div>
            <div className="stat-number">
              <AnimatedNumber value={stats.point_total} />
              <span className="stat-unit">个</span>
            </div>
            <div className="stat-sub">已登记巡检点位，扫码后自动带出巡检查项</div>
          </div>
        </Col>

        <Col xs={24} lg={16}>
          <Card className="rise" title="运行指标" style={d(300)}>
            <Row gutter={[24, 20]}>
              <Col xs={24} sm={8}>
                <div className="metric-label">巡检频次达标</div>
                <Progress percent={inspectionRate} strokeColor={{ from: "#2a5f4c", to: "#8fb3a3" }} trailColor="#eceae0" size={["100%", 8]} />
                <div className="metric-foot">近 30 天 {stats.inspection.last_30_days} 次 / 基准 30 次</div>
              </Col>
              <Col xs={24} sm={8}>
                <div className="metric-label">工单闭环率</div>
                <Progress percent={closeRate} strokeColor={{ from: "#35795f", to: "#c08a3e" }} trailColor="#eceae0" size={["100%", 8]} />
                <div className="metric-foot">已关闭 {stats.work_order.closed} / 共 {stats.work_order.total} 张</div>
              </Col>
              <Col xs={24} sm={8}>
                <div className="metric-label">风险提醒</div>
                <div className="risk-row">
                  <div>
                    <div className={`risk-number ${stats.work_order.overdue > 0 ? "risk-danger" : ""}`}>
                      <AnimatedNumber value={stats.work_order.overdue} />
                    </div>
                    <div className="risk-label">超期工单</div>
                  </div>
                  <div>
                    <div className={`risk-number ${stats.device.expiring > 0 ? "risk-warn" : ""}`}>
                      <AnimatedNumber value={stats.device.expiring} />
                    </div>
                    <div className="risk-label">到期设备</div>
                  </div>
                </div>
              </Col>
            </Row>
          </Card>
        </Col>
      </Row>
    </div>
  );
}
