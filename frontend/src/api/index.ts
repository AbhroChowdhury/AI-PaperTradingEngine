import axios from "axios";

export const apiClient = axios.create({
  baseURL: "http://localhost:8000/api",
  headers: {
    "Content-Type": "application/json",
  },
});

export interface User {
  id: string;
  handle: string;
}

export interface Position {
  symbol: string;
  qty: number;
  avg_cost: number;
}

export interface Portfolio {
  cash: number;
  positions: Position[];
  market_value: number;
  total_value: number;
  as_of: string;
}

export interface Trade {
  id: string;
  user_id: string;
  symbol: string;
  side: "BUY" | "SELL";
  quantity: number;
  price: number;
  timestamp: string;
}

export interface TradeRequest {
  user_id: string;
  symbol: string;
  side: "BUY" | "SELL";
  qty: number;
  price?: number;
}

export const getDemoUser = async (): Promise<User> => {
  const response = await apiClient.get("/user/demo");
  return response.data;
};

export const getPortfolio = async (userId: string): Promise<Portfolio> => {
  const response = await apiClient.get(`/portfolio?user_id=${userId}`);
  return response.data;
};

export const seedPrice = async (symbol: string, price: number): Promise<void> => {
  await apiClient.post("/price/seed", { symbol, price });
};

export const executeTrade = async (trade: TradeRequest): Promise<Trade> => {
  const response = await apiClient.post("/trades", trade);
  return response.data;
};

export const getAdvice = async (tradeId: string): Promise<{ advice: string }> => {
  const response = await apiClient.get(`/advice?last_trade_id=${tradeId}`);
  return response.data;
};

export const getPortfolioSummary = async (userId: string): Promise<{ summary: string }> => {
  const response = await apiClient.get(`/portfolio/summary?user_id=${userId}`);
  return response.data;
};
