import { NavLink, Route, Routes } from "react-router-dom";
import CampaignDetail from "./pages/CampaignDetail";
import CampaignNew from "./pages/CampaignNew";
import Dashboard from "./pages/Dashboard";
import Knowledge from "./pages/Knowledge";
import "./App.css";

export default function App() {
  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-mark">BC</span>
          <div>
            <strong>BigCity OS</strong>
            <small>Campaign & Loyalty</small>
          </div>
        </div>
        <nav>
          <NavLink to="/" end>
            Dashboard
          </NavLink>
          <NavLink to="/campaigns/new">New Order Brief</NavLink>
          <NavLink to="/knowledge">Knowledge Base</NavLink>
        </nav>
      </aside>
      <main className="main">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/campaigns/new" element={<CampaignNew />} />
          <Route path="/campaigns/:id" element={<CampaignDetail />} />
          <Route path="/knowledge" element={<Knowledge />} />
        </Routes>
      </main>
    </div>
  );
}
