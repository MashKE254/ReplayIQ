// frontend/src/apiService.ts
import axios from 'axios';

// Define the shape of our Candle data from the API
interface CandleData {
  timestamp: string; // ISO date string
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

// Create an Axios instance pointing to our backend
const apiClient = axios.create({
  baseURL: 'http://127.0.0.1:8000', // Your FastAPI server address
});

export const getMarketData = (
  asset: string,
  granularity: string,
  startTime: string, // Send as ISO strings
  endTime: string   // Send as ISO strings
) => {
  // Tell Axios to expect an array of CandleData
  return apiClient.get<CandleData[]>('/market-data/', {
    params: {
      asset: asset,
      granularity: granularity,
      start_time: startTime,
      end_time: endTime,
    },
  });
};