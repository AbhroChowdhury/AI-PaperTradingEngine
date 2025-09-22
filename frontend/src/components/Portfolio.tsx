import React from "react";
import {
  Card,
  CardContent,
  Typography,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Box,
} from "@mui/material";
import { Portfolio as PortfolioData } from "../api";

interface PortfolioProps {
  portfolio: PortfolioData | null;
}

const Portfolio: React.FC<PortfolioProps> = ({ portfolio }) => {
  if (!portfolio) {
    return (
      <Card>
        <CardContent>
          <Typography variant="h5">Portfolio</Typography>
          <Typography>Loading portfolio...</Typography>
        </CardContent>
      </Card>
    );
  }

  const formatCurrency = (value: number) =>
    new Intl.NumberFormat("en-US", {
      style: "currency",
      currency: "USD",
    }).format(value);

  return (
    <Card>
      <CardContent>
        <Typography variant="h5" gutterBottom>
          Portfolio Snapshot
        </Typography>
        <Box sx={{ display: "flex", justifyContent: "space-around", mb: 2 }}>
          <Typography>
            <strong>Cash:</strong> {formatCurrency(portfolio.cash)}
          </Typography>
          <Typography>
            <strong>Market Value:</strong>{" "}
            {formatCurrency(portfolio.market_value)}
          </Typography>
          <Typography>
            <strong>Total Value:</strong>{" "}
            {formatCurrency(portfolio.total_value)}
          </Typography>
        </Box>
        <TableContainer component={Paper}>
          <Table sx={{ minWidth: 650 }} aria-label="simple table">
            <TableHead>
              <TableRow>
                <TableCell>Symbol</TableCell>
                <TableCell align="right">Quantity</TableCell>
                <TableCell align="right">Average Cost</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {portfolio.positions.map((pos) => (
                <TableRow key={pos.symbol}>
                  <TableCell component="th" scope="row">
                    {pos.symbol}
                  </TableCell>
                  <TableCell align="right">{pos.qty}</TableCell>
                  <TableCell align="right">{formatCurrency(pos.avg_cost)}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      </CardContent>
    </Card>
  );
};

export default Portfolio;
