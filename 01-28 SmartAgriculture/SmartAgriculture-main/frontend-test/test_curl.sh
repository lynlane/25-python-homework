#!/bin/bash

# 配置测试参数
BASE_URL="http://localhost:54311/api/sensordata/history"
GREENHOUSE_ID=1

# 获取当前时间
NOW=$(date +"%Y-%m-%d %H:%M")
# 设置开始时间为当前时间前1小时
START_DATE=$(date -d "1 hour ago" +"%Y-%m-%d %H:%M")
# 设置结束时间为当前时间后1小时（超过数据库最新时间）
END_DATE=$(date -d "1 hour later" +"%Y-%m-%d %H:%M")

# 测试请求数据
TEST_DATA=$(cat << EOF
{
  "greenhouse_id": $GREENHOUSE_ID,
  "start_date": "$START_DATE",
  "end_date": "$END_DATE",
  "show_predict": true,
  "smooth_method": "median"
}
EOF
)

echo "=== 测试历史数据API ==="
echo "请求URL: $BASE_URL"
echo "大棚ID: $GREENHOUSE_ID"
echo "开始时间: $START_DATE"
echo "结束时间: $END_DATE"
echo "请求数据: $TEST_DATA"

# 使用curl发送请求
curl -X POST -H "Content-Type: application/json" -d "$TEST_DATA" "$BASE_URL" -v