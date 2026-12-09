import { Card } from "antd";

export default function Placeholder({ title }: { title: string }) {
  return (
    <Card title={title}>
      <p>此模块待开发（{title}）。</p>
    </Card>
  );
}
