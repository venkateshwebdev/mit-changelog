import React, { useState, useEffect } from "react";
import {
  Card,
  Row,
  Col,
  Button,
  Spin,
  message,
  Table,
  Form,
  Select,
  Tag,
} from "antd";
import { AlertOutlined, ReloadOutlined } from "@ant-design/icons";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import { logAIService } from "../services/api";
import "../styles/AnomalyDetection.css";

const AnomalyDetection = () => {
  const [loading, setLoading] = useState(false);
  const [data, setData] = useState(null);
  const [filterLoading, setFilterLoading] = useState(false);
  const [selectedAttributes, setSelectedAttributes] = useState({});
  const [form] = Form.useForm();

  useEffect(() => {
    // Auto-load on mount with default params matching original Dash GUI
    handleAnalyze({
      parsing_algorithm: "drain",
      vectorization_algorithm: "tfidf",
      anomaly_algorithm: "lof",
      time_interval: "1s", // Match original default
    });
  }, []);

  const handleAnalyze = async (values) => {
    setLoading(true);
    setSelectedAttributes({}); // Reset filters when running new analysis
    try {
      const response = await logAIService.anomalyDetection.analyze(values);

      if (response.data.status === "success") {
        setData(response.data.data);
        // Initialize selected attributes with "*" (all) for each attribute
        const initialSelection = {};
        if (response.data.data.attributes) {
          Object.keys(response.data.data.attributes).forEach((attr) => {
            initialSelection[attr] = "*"; // Select "all" initially
          });
          setSelectedAttributes(initialSelection);
        }
        message.success(
          `Analysis complete: ${response.data.data.total_logs} logs, ${response.data.data.total_groups} groups, ${response.data.data.total_anomaly_groups} anomalous groups`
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

  const handleAttributeChange = async (attributeName, value) => {
    const newSelection = {
      ...selectedAttributes,
      [attributeName]: value,
    };
    setSelectedAttributes(newSelection);

    // Check if any filters are active (not "*")
    const activeFilters = {};
    Object.keys(newSelection).forEach((key) => {
      if (newSelection[key] !== "*") {
        activeFilters[key] = newSelection[key];
      }
    });

    // If no active filters, re-run analysis to get unfiltered data
    if (Object.keys(activeFilters).length === 0) {
      message.info("Showing all results (no filters applied)");
      // Re-run analysis to restore original data
      handleAnalyze(form.getFieldsValue());
      return;
    }

    // Call filter API with active filters only
    setFilterLoading(true);
    try {
      const response = await logAIService.anomalyDetection.filter(
        activeFilters
      );
      if (response.data.status === "success") {
        // Update data with filtered results but keep attributes
        setData({
          ...response.data.data,
          attributes: data.attributes, // Keep original attributes for dropdowns
        });
        message.success(
          `Filtered: ${response.data.data.total_logs} logs, ${response.data.data.total_anomaly_groups} anomalous groups`
        );
      }
    } catch (error) {
      message.error(
        `Filter error: ${error.response?.data?.message || error.message}`
      );
    } finally {
      setFilterLoading(false);
    }
  };

  const onFinish = (values) => {
    handleAnalyze(values);
  };

  const prepareTimelineData = () => {
    if (!data || !data.timeline.timestamps.length) return [];
    return data.timeline.timestamps.map((timestamp, index) => ({
      time: new Date(timestamp).toLocaleTimeString(),
      fullTime: timestamp,
      normal: data.timeline.normal_counts[index],
      anomaly: data.timeline.anomaly_counts[index],
      total:
        data.timeline.normal_counts[index] +
        data.timeline.anomaly_counts[index],
    }));
  };

  const anomalyColumns = [
    {
      title: "Timestamp",
      dataIndex: "timestamp",
      key: "timestamp",
      render: (text) => (text ? new Date(text).toLocaleString() : "N/A"),
      width: 200,
      sorter: (a, b) => new Date(a.timestamp) - new Date(b.timestamp),
    },
    {
      title: "Log Message",
      dataIndex: "logline",
      key: "logline",
      ellipsis: true,
    },
    {
      title: "Event Type",
      dataIndex: "labels.eventType",
      key: "eventType",
      width: 150,
      render: (text) => text || "N/A",
    },
    {
      title: "Severity",
      dataIndex: "labels.severity",
      key: "severity",
      width: 120,
      render: (severity) => {
        const color =
          severity === "High" ? "red" : severity === "Low" ? "green" : "orange";
        return <Tag color={color}>{severity || "N/A"}</Tag>;
      },
    },
    {
      title: "Level",
      dataIndex: "level",
      key: "level",
      width: 100,
      render: (level) => {
        const color =
          level === "High" ? "red" : level === "Low" ? "green" : "orange";
        return <Tag color={color}>{level || "N/A"}</Tag>;
      },
    },
    {
      title: "Anomaly Score",
      dataIndex: "anomaly_score",
      key: "anomaly_score",
      width: 120,
      render: (score) => {
        const value = typeof score === "number" ? score.toFixed(3) : "N/A";
        const color = score > 0.8 ? "red" : score > 0.5 ? "orange" : "blue";
        return <Tag color={color}>{value}</Tag>;
      },
      sorter: (a, b) => (a.anomaly_score || 0) - (b.anomaly_score || 0),
    },
  ];

  return (
    <div className="anomaly-detection-page">
      <div className="page-header">
        <h1 className="page-title">
          <AlertOutlined /> Anomaly Detection
        </h1>
        <p className="page-description">
          Identify unusual patterns and anomalies in changelog logs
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
            vectorization_algorithm: "tfidf",
            anomaly_algorithm: "lof",
            time_interval: "1s",
          }}
        >
          <Form.Item name="parsing_algorithm" label="Parsing Algorithm">
            <Select style={{ width: 150 }}>
              <Select.Option value="drain">Drain</Select.Option>
              <Select.Option value="ael">AEL</Select.Option>
              <Select.Option value="iplom">IPLoM</Select.Option>
            </Select>
          </Form.Item>
          <Form.Item name="vectorization_algorithm" label="Vectorization">
            <Select style={{ width: 150 }}>
              <Select.Option value="tfidf">TF-IDF</Select.Option>
              <Select.Option value="word2vec">Word2Vec</Select.Option>
              <Select.Option value="fasttext">FastText</Select.Option>
            </Select>
          </Form.Item>
          <Form.Item name="anomaly_algorithm" label="Anomaly Algorithm">
            <Select style={{ width: 150 }}>
              <Select.Option value="lof">LOF</Select.Option>
              <Select.Option value="isolation_forest">
                Isolation Forest
              </Select.Option>
              <Select.Option value="one_class_svm">One-Class SVM</Select.Option>
            </Select>
          </Form.Item>
          <Form.Item name="time_interval" label="Time Interval">
            <Select style={{ width: 120 }}>
              <Select.Option value="1s">1 Second</Select.Option>
              <Select.Option value="1min">1 Minute</Select.Option>
              <Select.Option value="1h">1 Hour</Select.Option>
              <Select.Option value="1d">1 Day</Select.Option>
            </Select>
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
          <Spin size="large" tip="Detecting anomalies..." />
        </div>
      ) : data ? (
        <>
          {/* Summary and Attributes Row */}
          <Row gutter={16} style={{ marginBottom: 24 }}>
            <Col span={8}>
              <Card title="Summary" style={{ height: "100%" }}>
                <p>
                  <strong>Total Number Of Loglines:</strong> {data.total_logs}
                </p>
                <p>
                  <strong>Total Number Of Log Groups:</strong>{" "}
                  {data.total_groups || 0}
                </p>
                <p>
                  <strong>Total Number Of Anomalous Groups:</strong>{" "}
                  {data.total_anomaly_groups || 0}
                </p>
                <p>
                  <strong>Total Number of Anomalous Loglines:</strong>{" "}
                  {data.total_anomalies}
                </p>
              </Card>
            </Col>
            <Col span={16}>
              <Card
                title="Attributes"
                style={{ height: "100%" }}
                loading={filterLoading}
              >
                {data.attributes && Object.keys(data.attributes).length > 0 ? (
                  <Table
                    dataSource={[selectedAttributes]}
                    columns={Object.keys(data.attributes).map((attr) => ({
                      title: attr,
                      dataIndex: attr,
                      key: attr,
                      render: (value) => (
                        <Select
                          value={value}
                          onChange={(newValue) =>
                            handleAttributeChange(attr, newValue)
                          }
                          style={{ width: "100%" }}
                        >
                          <Select.Option key="*" value="*">
                            * (All)
                          </Select.Option>
                          {data.attributes[attr].map((option) => (
                            <Select.Option key={option} value={option}>
                              {option}
                            </Select.Option>
                          ))}
                        </Select>
                      ),
                    }))}
                    pagination={false}
                    showHeader={true}
                    size="small"
                  />
                ) : (
                  <p>No attributes available</p>
                )}
              </Card>
            </Col>
          </Row>

          {/* Timeseries Section */}
          <h2 style={{ marginTop: 24, marginBottom: 16 }}>Timeseries</h2>
          {data.timeline.timestamps.length > 0 && (
            <Card className="chart-container" style={{ marginBottom: 24 }}>
              <ResponsiveContainer width="100%" height={400}>
                <LineChart data={prepareTimelineData()}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis
                    dataKey="time"
                    angle={-45}
                    textAnchor="end"
                    height={80}
                  />
                  <YAxis
                    label={{
                      value: "value",
                      angle: -90,
                      position: "insideLeft",
                    }}
                  />
                  <Tooltip
                    content={({ active, payload }) => {
                      if (active && payload && payload.length) {
                        return (
                          <div
                            style={{
                              background: "white",
                              padding: "10px",
                              border: "1px solid #ccc",
                              borderRadius: "4px",
                            }}
                          >
                            <p>
                              <strong>{payload[0].payload.fullTime}</strong>
                            </p>
                            <p style={{ color: "#1890ff" }}>
                              Normal Logs: {payload[0].payload.normal}
                            </p>
                            <p style={{ color: "#ff4d4f" }}>
                              Anomalies: {payload[0].payload.anomaly}
                            </p>
                            <p style={{ color: "#52c41a" }}>
                              Total: {payload[0].payload.total}
                            </p>
                          </div>
                        );
                      }
                      return null;
                    }}
                  />
                  <Legend />
                  <Line
                    type="monotone"
                    dataKey="total"
                    stroke="#1890ff"
                    name="counts"
                    strokeWidth={2}
                    dot={false}
                  />
                  <Line
                    type="monotone"
                    dataKey="anomaly"
                    stroke="#ff4d4f"
                    name="anomaly_counts"
                    strokeWidth={2}
                    dot={false}
                  />
                </LineChart>
              </ResponsiveContainer>
            </Card>
          )}

          {/* Anomalies Table */}
          <h2 style={{ marginTop: 24, marginBottom: 16 }}>Anomalies</h2>
          <Card className="anomalies-table">
            <Table
              dataSource={data.anomalies}
              columns={anomalyColumns}
              rowKey={(record, index) => index}
              pagination={{
                pageSize: 20,
                showSizeChanger: true,
                showTotal: (total) => `Total ${total} anomalies`,
              }}
              scroll={{ x: true }}
              rowClassName={(record) =>
                record.anomaly_score > 0.8
                  ? "high-severity-row"
                  : record.anomaly_score > 0.5
                  ? "medium-severity-row"
                  : ""
              }
            />
          </Card>
        </>
      ) : (
        <Card>
          <div style={{ textAlign: "center", padding: "40px" }}>
            <p>Click "Analyze" to start anomaly detection</p>
          </div>
        </Card>
      )}
    </div>
  );
};

export default AnomalyDetection;
