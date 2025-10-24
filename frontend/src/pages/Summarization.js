import React, { useState, useEffect } from "react";
import {
  Card,
  Row,
  Col,
  Statistic,
  Button,
  Spin,
  message,
  Modal,
  Table,
  Form,
  InputNumber,
  Select,
} from "antd";
import {
  FileTextOutlined,
  BulbOutlined,
  ReloadOutlined,
  EyeOutlined,
} from "@ant-design/icons";
import {
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import { logAIService } from "../services/api";
import "../styles/Summarization.css";

const Summarization = () => {
  const [loading, setLoading] = useState(false);
  const [data, setData] = useState(null);
  const [modalVisible, setModalVisible] = useState(false);
  const [selectedPattern, setSelectedPattern] = useState(null);
  const [patternDetails, setPatternDetails] = useState(null);
  const [detailsLoading, setDetailsLoading] = useState(false);
  const [selectedPatternTimeline, setSelectedPatternTimeline] = useState(null);
  const [form] = Form.useForm();

  useEffect(() => {
    // Auto-load on mount
    handleAnalyze({ parsing_algorithm: "drain", sim_th: 0.8, depth: 4 });
  }, []);

  const handleAnalyze = async (values) => {
    setLoading(true);
    try {
      const response = await logAIService.summarization.analyze(values);

      if (response.data.status === "success") {
        setData(response.data.data);
        message.success(
          `Found ${response.data.data.total_patterns} patterns from ${response.data.data.total_logs} logs`
        );
      } else {
        message.error("Analysis failed");
      }
    } catch (error) {
      message.error(`Error: ${error.response?.data?.message || error.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handlePatternClick = async (pattern) => {
    setSelectedPattern(pattern);
    setModalVisible(true);
    setDetailsLoading(true);

    try {
      const response = await logAIService.summarization.getPatternDetails(
        pattern.pattern
      );

      if (response.data.status === "success") {
        setPatternDetails(response.data.data);
      } else {
        message.error("Failed to load pattern details");
      }
    } catch (error) {
      message.error(`Error: ${error.response?.data?.message || error.message}`);
    } finally {
      setDetailsLoading(false);
    }
  };

  // Handle clicking on occurrence bar - show pattern timeline
  const handleOccurrenceBarClick = async (entry) => {
    if (entry && entry.payload) {
      const pattern = entry.payload;
      setSelectedPattern(pattern);

      // Fetch pattern timeline from backend with 1 second frequency (same as LogAI)
      try {
        const response = await logAIService.summarization.getPatternDetails(
          pattern.pattern,
          { freq: "1s" }
        );

        if (response.data.status === "success" && response.data.data.timeline) {
          const timeline = response.data.data.timeline.timestamps.map(
            (ts, idx) => ({
              time: new Date(ts).toLocaleString("en-US", {
                month: "short",
                day: "numeric",
                hour: "2-digit",
                minute: "2-digit",
                second: "2-digit",
              }),
              timestamp: ts,
              count: response.data.data.timeline.counts[idx],
            })
          );
          setSelectedPatternTimeline(timeline);
        }
      } catch (error) {
        console.error("Failed to load pattern timeline:", error);
        message.error("Failed to load pattern timeline");
      }
    }
  };

  const onFinish = (values) => {
    handleAnalyze(values);
  };

  // Prepare occurrence distribution data (log scale)
  const prepareOccurrenceData = () => {
    if (!data) return [];
    return data.patterns.map((p, index) => ({
      order: index,
      pattern: p.pattern,
      counts: p.count,
      percentage: p.percentage,
    }));
  };

  const preparePatternTimelineData = () => {
    if (!selectedPatternTimeline || selectedPatternTimeline.length === 0)
      return [];
    return selectedPatternTimeline;
  };

  const detailColumns = [
    {
      title: "Timestamp",
      dataIndex: "timestamp",
      key: "timestamp",
      render: (text) => new Date(text).toLocaleString(),
      width: 200,
    },
    {
      title: "Log Message",
      dataIndex: "logline",
      key: "logline",
      ellipsis: true,
    },
    {
      title: "Level",
      dataIndex: "level",
      key: "level",
      width: 100,
    },
  ];

  return (
    <div className="summarization-page">
      <div className="page-header">
        <h1 className="page-title">
          <FileTextOutlined /> Log Pattern Summarization
        </h1>
        <p className="page-description">
          Analyze and identify patterns in changelog logs using parsing
          algorithms
        </p>
      </div>

      {/* Configuration Form */}
      <Card className="config-card" title="Configuration">
        <Form
          form={form}
          layout="inline"
          onFinish={onFinish}
          initialValues={{
            parsing_algorithm: "drain",
            sim_th: 0.8,
            depth: 4,
          }}
        >
          <Form.Item name="parsing_algorithm" label="Parsing Algorithm">
            <Select style={{ width: 150 }}>
              <Select.Option value="drain">Drain</Select.Option>
              <Select.Option value="ael">AEL</Select.Option>
              <Select.Option value="iplom">IPLoM</Select.Option>
            </Select>
          </Form.Item>
          <Form.Item name="sim_th" label="Similarity Threshold">
            <InputNumber min={0} max={1} step={0.1} style={{ width: 120 }} />
          </Form.Item>
          <Form.Item name="depth" label="Depth">
            <InputNumber min={1} max={10} style={{ width: 100 }} />
          </Form.Item>
          <Form.Item>
            <Button
              type="primary"
              htmlType="submit"
              icon={<ReloadOutlined />}
              loading={loading}
            >
              Analyze
            </Button>
          </Form.Item>
        </Form>
      </Card>

      {loading ? (
        <div className="loading-spinner">
          <Spin size="large" tip="Analyzing logs..." />
        </div>
      ) : data ? (
        <>
          {/* Statistics */}
          <Row gutter={16} style={{ marginBottom: 24 }}>
            <Col span={8}>
              <Card>
                <Statistic
                  title="Total Logs"
                  value={data.total_logs}
                  prefix={<FileTextOutlined />}
                  valueStyle={{ color: "#3f8600" }}
                />
              </Card>
            </Col>
            <Col span={8}>
              <Card>
                <Statistic
                  title="Unique Patterns"
                  value={data.total_patterns}
                  prefix={<BulbOutlined />}
                  valueStyle={{ color: "#1890ff" }}
                />
              </Card>
            </Col>
            <Col span={8}>
              <Card>
                <Statistic
                  title="Most Common"
                  value={`${data.patterns[0]?.percentage || 0}%`}
                  suffix={data.patterns[0]?.pattern || "N/A"}
                  valueStyle={{ color: "#cf1322" }}
                />
              </Card>
            </Col>
          </Row>

          {/* Charts Section - matching LogAI UI */}
          <Row gutter={16} style={{ marginBottom: 24 }}>
            <Col span={10}>
              <Card
                title="Occurrence Distribution (Log Scale)"
                className="chart-container"
                extra={
                  <span style={{ fontSize: "12px", color: "#666" }}>
                    Click on a bar to view trend
                  </span>
                }
              >
                <ResponsiveContainer width="100%" height={400}>
                  <BarChart data={prepareOccurrenceData()}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis
                      dataKey="order"
                      label={{
                        value: "log pattern",
                        position: "insideBottom",
                        offset: -5,
                      }}
                    />
                    <YAxis
                      scale="log"
                      domain={["auto", "auto"]}
                      label={{
                        value: "Occurrence (Log Scale)",
                        angle: -90,
                        position: "insideLeft",
                      }}
                      allowDataOverflow
                    />
                    <Tooltip
                      content={({ active, payload }) => {
                        if (active && payload && payload.length) {
                          const data = payload[0].payload;
                          return (
                            <div
                              style={{
                                backgroundColor: "white",
                                padding: "10px",
                                border: "1px solid #ccc",
                                borderRadius: "4px",
                              }}
                            >
                              <p style={{ margin: 0, fontWeight: "bold" }}>
                                Pattern #{data.order}
                              </p>
                              <p style={{ margin: "5px 0", fontSize: "12px" }}>
                                {data.pattern.substring(0, 60)}
                                {data.pattern.length > 60 ? "..." : ""}
                              </p>
                              <p style={{ margin: 0, color: "#1890ff" }}>
                                Occurrence: {data.counts}
                              </p>
                              <p style={{ margin: 0, color: "#52c41a" }}>
                                Percentage: {data.percentage}%
                              </p>
                            </div>
                          );
                        }
                        return null;
                      }}
                    />
                    <Bar
                      dataKey="counts"
                      fill="#5470c6"
                      onClick={handleOccurrenceBarClick}
                      style={{ cursor: "pointer" }}
                    />
                  </BarChart>
                </ResponsiveContainer>
              </Card>
            </Col>

            <Col span={14}>
              <Card
                title={
                  selectedPattern
                    ? `Trend of Occurrence: ${selectedPattern.pattern.substring(
                        0,
                        40
                      )}...`
                    : "Pattern Trend"
                }
                className="chart-container"
              >
                <ResponsiveContainer width="100%" height={400}>
                  {selectedPatternTimeline &&
                  selectedPatternTimeline.length > 0 ? (
                    <LineChart data={preparePatternTimelineData()}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis
                        dataKey="time"
                        angle={0}
                        textAnchor="middle"
                        height={60}
                        tick={{ fontSize: 11 }}
                        interval="preserveStartEnd"
                        label={{
                          value: "timestamp",
                          position: "insideBottom",
                          offset: -10,
                        }}
                      />
                      <YAxis
                        label={{
                          value: "Occurrence",
                          angle: -90,
                          position: "insideLeft",
                        }}
                      />
                      <Tooltip
                        content={({ active, payload }) => {
                          if (active && payload && payload.length) {
                            const data = payload[0].payload;
                            return (
                              <div
                                style={{
                                  backgroundColor: "white",
                                  padding: "10px",
                                  border: "1px solid #ccc",
                                  borderRadius: "4px",
                                }}
                              >
                                <p style={{ margin: 0, fontWeight: "bold" }}>
                                  {data.time}
                                </p>
                                <p
                                  style={{ margin: "5px 0", color: "#1890ff" }}
                                >
                                  Occurrence: {data.count}
                                </p>
                              </div>
                            );
                          }
                          return null;
                        }}
                      />
                      <Line
                        type="monotone"
                        dataKey="count"
                        stroke="#5470c6"
                        strokeWidth={1.5}
                        dot={{ r: 2, fill: "#5470c6" }}
                        activeDot={{ r: 4 }}
                        name="Occurrence"
                      />
                    </LineChart>
                  ) : (
                    <div
                      style={{
                        display: "flex",
                        justifyContent: "center",
                        alignItems: "center",
                        height: "400px",
                        color: "#999",
                      }}
                    >
                      <p>
                        Click on a pattern in the occurrence chart to see its
                        trend
                      </p>
                    </div>
                  )}
                </ResponsiveContainer>
              </Card>
            </Col>
          </Row>

          {/* Patterns Table */}
          <Card title="All Patterns" className="patterns-table">
            <Table
              dataSource={data.patterns}
              rowKey="pattern"
              pagination={{ pageSize: 10 }}
              columns={[
                {
                  title: "Pattern",
                  dataIndex: "pattern",
                  key: "pattern",
                  ellipsis: true,
                  width: "50%",
                },
                {
                  title: "Count",
                  dataIndex: "count",
                  key: "count",
                  sorter: (a, b) => a.count - b.count,
                  width: "15%",
                },
                {
                  title: "Percentage",
                  dataIndex: "percentage",
                  key: "percentage",
                  render: (val) => `${val}%`,
                  sorter: (a, b) => a.percentage - b.percentage,
                  width: "15%",
                },
                {
                  title: "Action",
                  key: "action",
                  render: (_, record) => (
                    <Button
                      type="link"
                      icon={<EyeOutlined />}
                      onClick={() => handlePatternClick(record)}
                    >
                      View Details
                    </Button>
                  ),
                  width: "20%",
                },
              ]}
            />
          </Card>
        </>
      ) : (
        <Card>
          <div style={{ textAlign: "center", padding: "40px" }}>
            <p>Click "Analyze" to start pattern analysis</p>
          </div>
        </Card>
      )}

      {/* Pattern Details Modal */}
      <Modal
        title={`Pattern Details: ${selectedPattern?.pattern || ""}`}
        open={modalVisible}
        onCancel={() => setModalVisible(false)}
        width={1000}
        footer={[
          <Button key="close" onClick={() => setModalVisible(false)}>
            Close
          </Button>,
        ]}
      >
        {detailsLoading ? (
          <div style={{ textAlign: "center", padding: "40px" }}>
            <Spin tip="Loading details..." />
          </div>
        ) : patternDetails ? (
          <>
            <p>
              <strong>Total Occurrences:</strong> {patternDetails.total_count}
            </p>
            <Table
              dataSource={patternDetails.logs}
              columns={detailColumns}
              rowKey={(record, index) => index}
              pagination={{ pageSize: 20 }}
              scroll={{ x: true }}
            />
          </>
        ) : null}
      </Modal>
    </div>
  );
};

export default Summarization;
