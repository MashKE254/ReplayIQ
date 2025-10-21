// frontend/src/MarketChart.tsx
import React, { useState } from 'react';
import AnyChart from 'anychart-react';
import 'anychart/modules/stock'; // This import is being resolved by vite.config.ts
import { getMarketData } from './apiService';
import axios from 'axios'; // Import axios for the type guard

// Define the type for AnyChart's data format (5 items)
type ChartRow = [number, number, number, number, number];

const MarketChart: React.FC = () => {
  const [chartData, setChartData] = useState<ChartRow[]>([]);
  const [error, setError] = useState<string>('');

  const fetchData = async () => {
    try {
      // These are the params you used to test in the docs
      const asset = 'EUR/USD';
      const granularity = 'M1';
      const startTime = '2025-10-21T02:30:00Z'; // Use ISO strings
      const endTime = '2025-10-21T03:30:00Z';

      setError(''); // Clear previous errors
      setChartData([]); // Clear previous data

      const response = await getMarketData(asset, granularity, startTime, endTime);
      
      // 1. Transform the API data into the format AnyChart needs
      const formattedData: ChartRow[] = response.data.map(candle => [
        new Date(candle.timestamp).getTime(), // JS timestamp (milliseconds)
        candle.open,
        candle.high,
        candle.low,
        candle.close,
        // Volume is removed to match the 5-item candlestick requirement
      ]);

      setChartData(formattedData);

    } catch (err: unknown) { // Use 'unknown' instead of 'any'
      console.error(err);
      
      // Use the Axios type guard to safely check the error
      if (axios.isAxiosError(err)) { 
        if (err.response && err.response.status === 404) {
          setError('No data found for this range. Try ingesting data first.');
        } else {
          setError('An Axios error occurred. Is the backend server running?');
        }
      } else {
        // Handle non-Axios errors
        setError('A non-network error occurred.');
      }
    }
  };

  // Configuration for the AnyChart Stock chart
  const complexSettings = {
    type: 'stock',
    charts: [
      {
        series: [
          {
            type: 'candlestick',
            data: chartData,
            name: 'EUR/USD',
          },
        ],
      },
    ],
    scroller: {
      series: [{ type: 'area', data: chartData }],
    },
  };

  return (
    <div style={{ width: '100%', height: '600px' }}>
      <h2>ReplayIQ Chart Viewer</h2>
      <button onClick={fetchData} style={{ marginBottom: '10px' }}>
        Fetch Market Data
      </button>
      
      {error && <p style={{ color: 'red' }}>{error}</p>}
      
      {chartData.length > 0 ? (
        <AnyChart
          {...complexSettings}
          id="stockChart"
        />
      ) : (
        <p>Click the button to load data.</p>
      )}
    </div>
  );
};

export default MarketChart;