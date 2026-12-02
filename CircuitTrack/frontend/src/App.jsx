import React, { useEffect, useState } from "react";

const API = "/api";
const statuses = ["Received", "Diagnosing", "Waiting for Parts", "Repairing", "Completed"];

async function api(path, options = {}) {
  const response = await fetch(`${API}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    const detail = Array.isArray(body.detail)
      ? body.detail.map((item) => item.msg).join("; ")
      : body.detail;
    throw new Error(detail || `Request failed (${response.status})`);
  }
  return response.status === 204 ? null : response.json();
}

const money = (value) => `$${Number(value || 0).toFixed(2)}`;
const statusClass = (status = "") =>
  `status status-${status.toLowerCase().replaceAll(" ", "-")}`;

function Empty({ children = "No records found." }) {
  return <div className="empty">{children}</div>;
}

function Metric({ label, value, tone = "blue" }) {
  return <div className={`metric-card tone-${tone}`}>
    <div className="metric-label">{label}</div><div className="metric-value">{value}</div>
  </div>;
}

function PageTitle({ eyebrow, title, description, actions }) {
  return <div className="page-title">
    <div><div className="eyebrow">{eyebrow}</div><h1>{title}</h1><p>{description}</p></div>
    {actions && <div className="page-actions">{actions}</div>}
  </div>;
}

function TableWrap({ children }) {
  return <div className="table-wrap">{children}</div>;
}

export default function App() {
  const [tab, setTab] = useState("Dashboard");
  const [data, setData] = useState({
    dashboard: null, customers: [], devices: [], repairs: [], parts: [],
    technicians: [], deviceTypes: [], suppliers: [], workload: [],
  });
  const [selectedRepair, setSelectedRepair] = useState(null);
  const [selectedDevice, setSelectedDevice] = useState(null);
  const [search, setSearch] = useState("");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState(true);

  async function refresh() {
    const [dashboard, customers, devices, repairs, parts, technicians, deviceTypes, suppliers, workload] =
      await Promise.all([
        api("/dashboard"), api("/customers"), api("/devices"), api("/repairs"),
        api("/parts"), api("/technicians"), api("/device-types"),
        api("/suppliers"), api("/reports/workload"),
      ]);
    setData({ dashboard, customers, devices, repairs, parts, technicians, deviceTypes, suppliers, workload });
  }

  useEffect(() => {
    (async () => {
      try { await refresh(); } catch (e) { setError(e.message); } finally { setBusy(false); }
    })();
  }, []);

  async function perform(task, success, afterRefresh) {
    setBusy(true); setError(""); setNotice("");
    try {
      const result = await task();
      await refresh();
      if (afterRefresh) await afterRefresh(result);
      setNotice(success);
      window.setTimeout(() => setNotice(""), 3500);
      return true;
    } catch (e) {
      setError(e.message);
      return false;
    } finally { setBusy(false); }
  }

  async function openRepair(id) {
    setBusy(true);
    try { setSelectedRepair(await api(`/repairs/${id}`)); setTab("Repair Detail"); setError(""); }
    catch (e) { setError(e.message); }
    finally { setBusy(false); }
  }

  async function openDevice(id) {
    setBusy(true);
    try { setSelectedDevice(await api(`/devices/${id}/history`)); setTab("Device History"); setError(""); }
    catch (e) { setError(e.message); }
    finally { setBusy(false); }
  }

  const nav = ["Dashboard", "Customers", "Devices", "Repairs", "Inventory", "Reports"];
  return <div className="shell">
    <header className="topbar">
      <button className="brand" onClick={() => setTab("Dashboard")}>
        <span className="brand-mark">CT</span>
        <span><strong>CircuitTrack</strong><small>Repair operations</small></span>
      </button>
      <label className="global-search">
        <span>Search</span>
        <input value={search} onChange={(e) => setSearch(e.target.value)}
          placeholder="Customer, device, repair, or part" />
      </label>
      <div className="system-state"><span className="online-dot" /> Database online</div>
    </header>
    <nav className="nav-tabs" aria-label="Primary navigation">
      {nav.map((name) => <button key={name} className={tab === name ? "active" : ""}
        onClick={() => setTab(name)}>{name}</button>)}
    </nav>
    <main className="content">
      {busy && <div className="progress" />}
      {error && <div className="alert error-alert"><b>Could not complete that action.</b> {error}<button onClick={() => setError("")}>Dismiss</button></div>}
      {notice && <div className="alert success-alert">{notice}</div>}
      {tab === "Dashboard" && <Dashboard data={data.dashboard} openRepair={openRepair} go={setTab} />}
      {tab === "Customers" && <Customers customers={data.customers} search={search} perform={perform} openRepair={openRepair} />}
      {tab === "Devices" && <Devices devices={data.devices} customers={data.customers}
        deviceTypes={data.deviceTypes} search={search} perform={perform} openDevice={openDevice} />}
      {tab === "Repairs" && <Repairs repairs={data.repairs} devices={data.devices}
        search={search} perform={perform} openRepair={openRepair} />}
      {tab === "Inventory" && <Inventory parts={data.parts} suppliers={data.suppliers}
        search={search} perform={perform} />}
      {tab === "Reports" && <Reports dashboard={data.dashboard} workload={data.workload}
        customers={data.customers} parts={data.parts} openRepair={openRepair} />}
      {tab === "Repair Detail" && <RepairDetail data={selectedRepair}
        technicians={data.technicians} parts={data.parts} perform={perform}
        onBack={() => setTab("Repairs")}
        reload={async () => setSelectedRepair(await api(`/repairs/${selectedRepair.repair.repair_id}`))} />}
      {tab === "Device History" && <DeviceHistory data={selectedDevice}
        openRepair={openRepair} onBack={() => setTab("Devices")} />}
    </main>
    <footer>Course project demonstration build - fictional sample data</footer>
  </div>;
}

function Dashboard({ data, openRepair, go }) {
  if (!data) return <Empty>Loading dashboard...</Empty>;
  const c = data.counts;
  const s = data.completed_cost_stats || {};
  return <>
    <PageTitle eyebrow="Operations overview" title="Repair shop dashboard"
      description="A live view of work in progress, inventory, customers, and completed repair value."
      actions={<><button className="secondary" onClick={() => go("Customers")}>New customer</button>
        <button className="primary" onClick={() => go("Repairs")}>New repair</button></>} />
    <div className="metrics-grid">
      <Metric label="Active repairs" value={c.active_repairs} />
      <Metric label="Waiting for parts" value={c.waiting_for_parts} tone="amber" />
      <Metric label="Completed" value={c.completed_repairs} tone="green" />
      <Metric label="Low-stock parts" value={c.low_stock_parts} tone="red" />
    </div>
    <div className="dashboard-grid">
      <section className="panel span-2">
        <div className="panel-heading"><div><h2>Recent repair jobs</h2><p>Open a row to manage the repair.</p></div>
          <button className="text-button" onClick={() => go("Repairs")}>View all</button></div>
        <TableWrap><table><thead><tr><th>Repair</th><th>Customer</th><th>Device</th><th>Received</th><th>Status</th></tr></thead>
          <tbody>{data.recent_repairs.map((r) => <tr key={r.repair_id} className="clickable"
            onClick={() => openRepair(r.repair_id)}><td><b>#{r.repair_id}</b></td>
            <td>{r.customer_name}</td><td>{r.device_name}</td><td>{r.date_received}</td>
            <td><span className={statusClass(r.status)}>{r.status}</span></td></tr>)}</tbody>
        </table></TableWrap>
      </section>
      <section className="panel summary-card">
        <div className="panel-heading"><div><h2>Completed repair value</h2><p>All completed jobs</p></div></div>
        <div className="hero-number">{money(s.avg_cost)}</div><div className="muted">average total cost</div>
        <dl className="summary-list"><div><dt>Minimum</dt><dd>{money(s.min_cost)}</dd></div>
          <div><dt>Maximum</dt><dd>{money(s.max_cost)}</dd></div>
          <div><dt>Completed</dt><dd>{s.completed_count || 0}</dd></div></dl>
      </section>
    </div>
  </>;
}

function Customers({ customers, search, perform, openRepair }) {
  const blank = { first_name: "", last_name: "", email: "", phone: "", street: "", city: "", state: "MO", zip_code: "" };
  const [form, setForm] = useState(blank);
  const [history, setHistory] = useState(null);
  const filtered = customers.filter((c) =>
    `${c.customer_id} ${c.first_name} ${c.last_name} ${c.email || ""} ${c.city || ""}`
      .toLowerCase().includes(search.toLowerCase()));
  async function submit(e) {
    e.preventDefault();
    const payload = {
      first_name: form.first_name, last_name: form.last_name, email: form.email || null,
      phone_numbers: form.phone ? [form.phone] : [], street: form.street || null,
      city: form.city || null, state: form.state || null, zip_code: form.zip_code || null,
    };
    if (await perform(() => api("/customers", { method: "POST", body: JSON.stringify(payload) }), "Customer added.")) setForm(blank);
  }
  return <>
    <PageTitle eyebrow="Customer records" title="Customers"
      description="Register customers and review every device and repair associated with them." />
    <section className="panel form-panel">
      <div className="panel-heading"><div><h2>Add customer</h2><p>Required fields are marked.</p></div></div>
      <form className="form-grid" onSubmit={submit}>
        <label>First name *<input required maxLength="50" value={form.first_name} onChange={(e) => setForm({ ...form, first_name: e.target.value })} /></label>
        <label>Last name *<input required maxLength="50" value={form.last_name} onChange={(e) => setForm({ ...form, last_name: e.target.value })} /></label>
        <label>Email<input type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} /></label>
        <label>Phone<input value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} /></label>
        <label className="wide">Street<input value={form.street} onChange={(e) => setForm({ ...form, street: e.target.value })} /></label>
        <label>City<input value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} /></label>
        <label>State<input maxLength="2" value={form.state} onChange={(e) => setForm({ ...form, state: e.target.value.toUpperCase() })} /></label>
        <label>ZIP code<input value={form.zip_code} onChange={(e) => setForm({ ...form, zip_code: e.target.value })} /></label>
        <div className="form-actions"><button className="primary">Add customer</button></div>
      </form>
    </section>
    <section className="panel">
      <div className="panel-heading"><div><h2>Customer directory</h2><p>{filtered.length} records shown</p></div></div>
      {filtered.length ? <TableWrap><table><thead><tr><th>ID</th><th>Customer</th><th>Email</th><th>Location</th><th>History</th></tr></thead>
        <tbody>{filtered.map((c) => <tr key={c.customer_id}><td>#{c.customer_id}</td>
          <td><b>{c.first_name} {c.last_name}</b></td><td>{c.email || "Not provided"}</td>
          <td>{[c.city, c.state].filter(Boolean).join(", ") || "Not provided"}</td>
          <td><button className="secondary small" onClick={async () => setHistory(await api(`/customers/${c.customer_id}/history`))}>View history</button></td></tr>)}</tbody>
      </table></TableWrap> : <Empty />}
    </section>
    {history && <section className="panel">
      <div className="panel-heading"><div><h2>{history.customer.first_name} {history.customer.last_name}</h2><p>Devices and repairs</p></div>
        <button className="text-button" onClick={() => setHistory(null)}>Close</button></div>
      {history.history.length ? <TableWrap><table><thead><tr><th>Device</th><th>Type</th><th>Repair</th><th>Date</th><th>Status</th><th>Problem</th></tr></thead>
        <tbody>{history.history.map((h, i) => <tr key={`${h.device_id}-${h.repair_id || i}`}
          className={h.repair_id ? "clickable" : ""} onClick={() => h.repair_id && openRepair(h.repair_id)}>
          <td><b>{h.brand} {h.model}</b></td><td>{h.type_name}</td><td>{h.repair_id ? `#${h.repair_id}` : "No repairs"}</td>
          <td>{h.date_received || "-"}</td><td>{h.status ? <span className={statusClass(h.status)}>{h.status}</span> : "-"}</td>
          <td>{h.problem_description || "-"}</td></tr>)}</tbody></table></TableWrap>
        : <Empty>No devices registered for this customer.</Empty>}
    </section>}
  </>;
}

function Devices({ devices, customers, deviceTypes, search, perform, openDevice }) {
  const blank = { customer_id: "", device_type_id: "", brand: "", model: "", serial_number: "" };
  const [form, setForm] = useState(blank);
  const filtered = devices.filter((d) =>
    `${d.device_id} ${d.customer_name} ${d.type_name} ${d.brand} ${d.model} ${d.serial_number || ""}`
      .toLowerCase().includes(search.toLowerCase()));
  async function submit(e) {
    e.preventDefault();
    const payload = { ...form, customer_id: Number(form.customer_id), device_type_id: Number(form.device_type_id), serial_number: form.serial_number || null };
    if (await perform(() => api("/devices", { method: "POST", body: JSON.stringify(payload) }), "Device registered.")) setForm(blank);
  }
  return <>
    <PageTitle eyebrow="Asset registry" title="Devices"
      description="Connect each device to its customer and keep a complete service history." />
    <section className="panel form-panel"><div className="panel-heading"><div><h2>Register device</h2><p>Serial numbers must be unique when provided.</p></div></div>
      <form className="form-grid" onSubmit={submit}>
        <label>Owner *<select required value={form.customer_id} onChange={(e) => setForm({ ...form, customer_id: e.target.value })}>
          <option value="">Select customer</option>{customers.map((c) => <option key={c.customer_id} value={c.customer_id}>{c.first_name} {c.last_name}</option>)}</select></label>
        <label>Device type *<select required value={form.device_type_id} onChange={(e) => setForm({ ...form, device_type_id: e.target.value })}>
          <option value="">Select type</option>{deviceTypes.map((t) => <option key={t.device_type_id} value={t.device_type_id}>{t.type_name}</option>)}</select></label>
        <label>Brand *<input required value={form.brand} onChange={(e) => setForm({ ...form, brand: e.target.value })} /></label>
        <label>Model *<input required value={form.model} onChange={(e) => setForm({ ...form, model: e.target.value })} /></label>
        <label>Serial number<input value={form.serial_number} onChange={(e) => setForm({ ...form, serial_number: e.target.value })} /></label>
        <div className="form-actions"><button className="primary">Register device</button></div>
      </form>
    </section>
    <section className="panel"><div className="panel-heading"><div><h2>Device registry</h2><p>{filtered.length} records shown</p></div></div>
      {filtered.length ? <TableWrap><table><thead><tr><th>ID</th><th>Owner</th><th>Type</th><th>Device</th><th>Serial</th><th>History</th></tr></thead>
        <tbody>{filtered.map((d) => <tr key={d.device_id}><td>#{d.device_id}</td><td>{d.customer_name}</td><td>{d.type_name}</td>
          <td><b>{d.brand} {d.model}</b></td><td><code>{d.serial_number || "Not provided"}</code></td>
          <td><button className="secondary small" onClick={() => openDevice(d.device_id)}>View history</button></td></tr>)}</tbody>
      </table></TableWrap> : <Empty />}
    </section>
  </>;
}

function Repairs({ repairs, devices, search, perform, openRepair }) {
  const [status, setStatus] = useState("All");
  const [form, setForm] = useState({ device_id: "", problem_description: "", labor_cost: "0" });
  const filtered = repairs.filter((r) => (status === "All" || r.status === status) &&
    `${r.repair_id} ${r.customer_name} ${r.device_name} ${r.problem_description}`.toLowerCase().includes(search.toLowerCase()));
  async function submit(e) {
    e.preventDefault();
    const payload = { device_id: Number(form.device_id), problem_description: form.problem_description, labor_cost: Number(form.labor_cost || 0) };
    if (await perform(() => api("/repairs", { method: "POST", body: JSON.stringify(payload) }), "Repair job created."))
      setForm({ device_id: "", problem_description: "", labor_cost: "0" });
  }
  return <>
    <PageTitle eyebrow="Service workflow" title="Repair jobs"
      description="Open, filter, and manage repair work from intake through completion." />
    <section className="panel form-panel"><div className="panel-heading"><div><h2>Create repair job</h2><p>New jobs begin in Received status.</p></div></div>
      <form className="form-grid" onSubmit={submit}>
        <label className="wide">Device *<select required value={form.device_id} onChange={(e) => setForm({ ...form, device_id: e.target.value })}>
          <option value="">Select customer and device</option>{devices.map((d) => <option key={d.device_id} value={d.device_id}>{d.customer_name} - {d.brand} {d.model}</option>)}</select></label>
        <label className="wide">Reported problem *<input required value={form.problem_description} onChange={(e) => setForm({ ...form, problem_description: e.target.value })} /></label>
        <label>Labor estimate<input type="number" min="0" step="0.01" value={form.labor_cost} onChange={(e) => setForm({ ...form, labor_cost: e.target.value })} /></label>
        <div className="form-actions"><button className="primary">Create repair</button></div>
      </form>
    </section>
    <section className="panel"><div className="panel-heading"><div><h2>Repair queue</h2><p>{filtered.length} jobs shown</p></div>
      <label className="compact-field">Status<select value={status} onChange={(e) => setStatus(e.target.value)}>
        <option>All</option>{statuses.map((s) => <option key={s}>{s}</option>)}</select></label></div>
      {filtered.length ? <TableWrap><table><thead><tr><th>Repair</th><th>Customer</th><th>Device</th><th>Received</th><th>Status</th><th>Problem</th></tr></thead>
        <tbody>{filtered.map((r) => <tr key={r.repair_id} className="clickable" onClick={() => openRepair(r.repair_id)}>
          <td><b>#{r.repair_id}</b></td><td>{r.customer_name}</td><td>{r.device_name}</td><td>{r.date_received}</td>
          <td><span className={statusClass(r.status)}>{r.status}</span></td><td className="truncate">{r.problem_description}</td></tr>)}</tbody>
      </table></TableWrap> : <Empty />}
    </section>
  </>;
}

function RepairDetail({ data, technicians, parts, perform, reload, onBack }) {
  const [status, setStatus] = useState(data?.repair.status || "Received");
  const [tech, setTech] = useState({ technician_id: "", hours_worked: "0" });
  const [part, setPart] = useState({ part_id: "", quantity_used: "1" });
  const [diag, setDiag] = useState({ technician_id: "", description: "", result: "" });
  useEffect(() => { if (data) setStatus(data.repair.status); }, [data]);
  if (!data) return <Empty>Select a repair from the repair queue.</Empty>;
  const id = data.repair.repair_id;
  const action = (task, message) => perform(task, message, reload);
  return <>
    <PageTitle eyebrow="Repair workspace" title={`Repair #${id}`}
      description={`${data.repair.customer_name} - ${data.repair.brand} ${data.repair.model}`}
      actions={<button className="secondary" onClick={onBack}>Back to repairs</button>} />
    <section className="repair-hero">
      <div><span className={statusClass(data.repair.status)}>{data.repair.status}</span>
        <h2>{data.repair.problem_description}</h2>
        <p>Received {data.repair.date_received}{data.repair.completion_date ? ` - Completed ${data.repair.completion_date}` : ""}</p></div>
      <div className="cost-total"><span>Total repair cost</span><strong>{money(data.total_cost)}</strong>
        <small>{money(data.repair.labor_cost)} labor + {money(data.parts_total)} parts</small></div>
    </section>
    <div className="detail-layout">
      <section className="panel"><div className="panel-heading"><div><h2>Status</h2><p>Update the workflow stage.</p></div></div>
        <div className="inline-form"><select value={status} onChange={(e) => setStatus(e.target.value)}>{statuses.map((s) => <option key={s}>{s}</option>)}</select>
          <button className="primary" onClick={() => action(() => api(`/repairs/${id}/status`, { method: "PATCH", body: JSON.stringify({ status }) }), "Repair status updated.")}>Save status</button></div>
      </section>
      <section className="panel"><div className="panel-heading"><div><h2>Assigned technicians</h2><p>Track work time by technician.</p></div></div>
        {data.technicians.length ? <ul className="record-list">{data.technicians.map((t) => <li key={t.technician_id}>
          <span><b>{t.technician_name}</b><small>Technician #{t.technician_id}</small></span><strong>{Number(t.hours_worked).toFixed(2)} h</strong></li>)}</ul>
          : <Empty>No technicians assigned.</Empty>}
        <div className="inline-form"><select value={tech.technician_id} onChange={(e) => setTech({ ...tech, technician_id: e.target.value })}>
          <option value="">Select technician</option>{technicians.map((t) => <option key={t.technician_id} value={t.technician_id}>{t.first_name} {t.last_name}</option>)}</select>
          <input aria-label="Hours worked" type="number" min="0" step="0.25" value={tech.hours_worked} onChange={(e) => setTech({ ...tech, hours_worked: e.target.value })} />
          <button className="secondary" disabled={!tech.technician_id} onClick={() => action(() => api(`/repairs/${id}/technicians`, { method: "POST", body: JSON.stringify({ technician_id: Number(tech.technician_id), hours_worked: Number(tech.hours_worked) }) }), "Technician assignment saved.")}>Assign / update</button></div>
      </section>
      <section className="panel span-2"><div className="panel-heading"><div><h2>Diagnostic log</h2><p>Ordered diagnostic steps for this repair.</p></div></div>
        {data.diagnostics.length ? <TableWrap><table><thead><tr><th>Step</th><th>Technician</th><th>Action</th><th>Result</th><th>Date</th></tr></thead>
          <tbody>{data.diagnostics.map((d) => <tr key={d.step_number}><td>#{d.step_number}</td><td>{d.technician_name}</td><td>{d.description}</td><td>{d.result || "Pending"}</td><td>{d.date_performed}</td></tr>)}</tbody>
        </table></TableWrap> : <Empty>No diagnostic work recorded.</Empty>}
        <div className="inline-form"><select value={diag.technician_id} onChange={(e) => setDiag({ ...diag, technician_id: e.target.value })}>
          <option value="">Technician</option>{technicians.map((t) => <option key={t.technician_id} value={t.technician_id}>{t.first_name} {t.last_name}</option>)}</select>
          <input placeholder="Diagnostic action" value={diag.description} onChange={(e) => setDiag({ ...diag, description: e.target.value })} />
          <input placeholder="Result" value={diag.result} onChange={(e) => setDiag({ ...diag, result: e.target.value })} />
          <button className="secondary" disabled={!diag.technician_id || !diag.description.trim()}
            onClick={async () => { const ok = await action(() => api(`/repairs/${id}/diagnostics`, { method: "POST", body: JSON.stringify({ technician_id: Number(diag.technician_id), description: diag.description, result: diag.result || null }) }), "Diagnostic step recorded."); if (ok) setDiag({ technician_id: "", description: "", result: "" }); }}>Add step</button></div>
      </section>
      <section className="panel span-2"><div className="panel-heading"><div><h2>Parts used</h2><p>Inventory is deducted in the same transaction.</p></div><strong>{money(data.parts_total)}</strong></div>
        {data.parts.length ? <TableWrap><table><thead><tr><th>Part</th><th>Quantity</th><th>Historical price</th><th>Line total</th></tr></thead>
          <tbody>{data.parts.map((p) => <tr key={p.part_id}><td><b>{p.part_name}</b></td><td>{p.quantity_used}</td><td>{money(p.price_at_time_of_repair)}</td><td>{money(p.line_total)}</td></tr>)}</tbody>
        </table></TableWrap> : <Empty>No parts have been used.</Empty>}
        <div className="inline-form"><select value={part.part_id} onChange={(e) => setPart({ ...part, part_id: e.target.value })}>
          <option value="">Select part</option>{parts.map((p) => <option key={p.part_id} value={p.part_id}>{p.part_name} ({p.quantity_in_stock} available)</option>)}</select>
          <input aria-label="Quantity" type="number" min="1" value={part.quantity_used} onChange={(e) => setPart({ ...part, quantity_used: e.target.value })} />
          <button className="secondary" disabled={!part.part_id} onClick={() => action(() => api(`/repairs/${id}/parts`, { method: "POST", body: JSON.stringify({ part_id: Number(part.part_id), quantity_used: Number(part.quantity_used) }) }), "Part added and inventory updated.")}>Add part</button></div>
      </section>
    </div>
  </>;
}

function DeviceHistory({ data, openRepair, onBack }) {
  if (!data) return <Empty>Select a device first.</Empty>;
  const d = data.device;
  return <>
    <PageTitle eyebrow="Service history" title={`${d.brand} ${d.model}`}
      description={`${d.customer_name} - ${d.type_name} - ${d.serial_number || "No serial number"}`}
      actions={<button className="secondary" onClick={onBack}>Back to devices</button>} />
    <section className="panel"><div className="panel-heading"><div><h2>Repair history</h2><p>{data.repairs.length} repair jobs for this device</p></div></div>
      {data.repairs.length ? <div className="timeline">{data.repairs.map((r) => <article key={r.repair_id}>
        <div className="timeline-dot" /><div className="timeline-card"><div className="timeline-title">
          <button className="link-title" onClick={() => openRepair(r.repair_id)}>Repair #{r.repair_id}</button>
          <span className={statusClass(r.status)}>{r.status}</span></div>
          <p><b>{r.problem_description}</b></p><small>Received {r.date_received}{r.completion_date ? ` - Completed ${r.completion_date}` : ""}</small>
          <h3>Diagnostics</h3>{r.diagnostics.length ? <ul>{r.diagnostics.map((step) => <li key={step.step_number}>
            <b>#{step.step_number} {step.description}</b> - {step.result || "No result"} <span className="muted">({step.technician_name})</span></li>)}</ul>
            : <p className="muted">No diagnostic steps recorded.</p>}</div></article>)}</div>
        : <Empty>This device has no repair history.</Empty>}
    </section>
  </>;
}

function Inventory({ parts, suppliers, search, perform }) {
  const blankPart = { part_name: "", description: "", unit_cost: "", quantity_in_stock: "" };
  const blankSupplier = { supplier_name: "", email: "", phone_number: "" };
  const [partForm, setPartForm] = useState(blankPart);
  const [editingPart, setEditingPart] = useState(null);
  const [supplierForm, setSupplierForm] = useState(blankSupplier);
  const [selectedPart, setSelectedPart] = useState(null);
  const [quotes, setQuotes] = useState([]);
  const [quote, setQuote] = useState({ supplier_id: "", supplier_price: "" });
  const filtered = parts.filter((p) => `${p.part_id} ${p.part_name} ${p.description || ""}`.toLowerCase().includes(search.toLowerCase()));

  async function loadQuotes(part) { setSelectedPart(part); setQuotes(await api(`/parts/${part.part_id}/suppliers`)); }
  async function savePart(e) {
    e.preventDefault();
    const payload = { ...partForm, unit_cost: Number(partForm.unit_cost), quantity_in_stock: Number(partForm.quantity_in_stock) };
    const ok = await perform(() => api(editingPart ? `/parts/${editingPart}` : "/parts",
      { method: editingPart ? "PUT" : "POST", body: JSON.stringify(payload) }),
      editingPart ? "Inventory updated." : "Part added.",
      selectedPart?.part_id === editingPart ? async () => loadQuotes({ ...selectedPart, ...payload }) : null);
    if (ok) { setPartForm(blankPart); setEditingPart(null); }
  }
  function editPart(p) {
    setEditingPart(p.part_id);
    setPartForm({ part_name: p.part_name, description: p.description || "", unit_cost: p.unit_cost, quantity_in_stock: p.quantity_in_stock });
  }
  async function removePart(id) {
    if (!window.confirm("Delete this unused part? Historical repair references will prevent deletion.")) return;
    await perform(() => api(`/parts/${id}`, { method: "DELETE" }), "Part deleted.");
  }
  async function addSupplier(e) {
    e.preventDefault();
    const payload = { ...supplierForm, email: supplierForm.email || null, phone_number: supplierForm.phone_number || null };
    if (await perform(() => api("/suppliers", { method: "POST", body: JSON.stringify(payload) }), "Supplier added.")) setSupplierForm(blankSupplier);
  }
  async function saveQuote(e) {
    e.preventDefault();
    await perform(() => api("/supplier-quotes", { method: "PUT", body: JSON.stringify({
      supplier_id: Number(quote.supplier_id), part_id: selectedPart.part_id, supplier_price: Number(quote.supplier_price),
    }) }), "Supplier quote saved.", async () => loadQuotes(selectedPart));
  }
  return <>
    <PageTitle eyebrow="Stock and sourcing" title="Inventory & suppliers"
      description="Maintain on-hand quantities, costs, suppliers, and current supplier quotes." />
    <div className="inventory-layout">
      <section className="panel span-2"><div className="panel-heading"><div><h2>Parts inventory</h2><p>Select a part to compare supplier quotes.</p></div></div>
        {filtered.length ? <TableWrap><table><thead><tr><th>Part</th><th>Unit cost</th><th>In stock</th><th>Stock status</th><th>Actions</th></tr></thead>
          <tbody>{filtered.map((p) => <tr key={p.part_id} className={selectedPart?.part_id === p.part_id ? "selected-row" : ""}>
            <td><button className="link-title" onClick={() => loadQuotes(p)}>{p.part_name}</button><small className="cell-note">{p.description || "No description"}</small></td>
            <td>{money(p.unit_cost)}</td><td><b>{p.quantity_in_stock}</b></td>
            <td>{p.quantity_in_stock <= 5 ? <span className="stock low">Low stock</span> : <span className="stock good">In stock</span>}</td>
            <td><div className="row-actions"><button className="secondary small" onClick={() => editPart(p)}>Edit</button>
              <button className="danger small" onClick={() => removePart(p.part_id)}>Delete</button></div></td></tr>)}</tbody>
        </table></TableWrap> : <Empty />}
      </section>
      <section className="panel"><div className="panel-heading"><div><h2>{editingPart ? "Edit inventory" : "Add part"}</h2><p>{editingPart ? `Updating part #${editingPart}` : "Create a stocked part record."}</p></div>
        {editingPart && <button className="text-button" onClick={() => { setEditingPart(null); setPartForm(blankPart); }}>Cancel</button>}</div>
        <form className="stack-form" onSubmit={savePart}>
          <label>Part name *<input required value={partForm.part_name} onChange={(e) => setPartForm({ ...partForm, part_name: e.target.value })} /></label>
          <label>Description<textarea rows="2" value={partForm.description} onChange={(e) => setPartForm({ ...partForm, description: e.target.value })} /></label>
          <div className="split"><label>Unit cost *<input required type="number" min="0" step="0.01" value={partForm.unit_cost} onChange={(e) => setPartForm({ ...partForm, unit_cost: e.target.value })} /></label>
            <label>Quantity *<input required type="number" min="0" step="1" value={partForm.quantity_in_stock} onChange={(e) => setPartForm({ ...partForm, quantity_in_stock: e.target.value })} /></label></div>
          <button className="primary">{editingPart ? "Save changes" : "Add part"}</button>
        </form>
      </section>
      <section className="panel span-2"><div className="panel-heading"><div><h2>Supplier quotes{selectedPart ? ` - ${selectedPart.part_name}` : ""}</h2>
        <p>{selectedPart ? "Lowest price appears first." : "Select a part from inventory."}</p></div></div>
        {selectedPart ? <>{quotes.length ? <TableWrap><table><thead><tr><th>Supplier</th><th>Email</th><th>Phone</th><th>Quoted price</th></tr></thead>
          <tbody>{quotes.map((q) => <tr key={q.supplier_id}><td><b>{q.supplier_name}</b></td><td>{q.email || "-"}</td><td>{q.phone_number || "-"}</td><td><b>{money(q.supplier_price)}</b></td></tr>)}</tbody>
        </table></TableWrap> : <Empty>No supplier quotes for this part.</Empty>}
          <form className="inline-form" onSubmit={saveQuote}><select required value={quote.supplier_id} onChange={(e) => setQuote({ ...quote, supplier_id: e.target.value })}>
            <option value="">Select supplier</option>{suppliers.map((s) => <option key={s.supplier_id} value={s.supplier_id}>{s.supplier_name}</option>)}</select>
            <input required type="number" min="0" step="0.01" placeholder="Quoted price" value={quote.supplier_price} onChange={(e) => setQuote({ ...quote, supplier_price: e.target.value })} />
            <button className="secondary">Save quote</button></form></> : <Empty>Select a part to manage quotes.</Empty>}
      </section>
      <section className="panel"><div className="panel-heading"><div><h2>Add supplier</h2><p>Store sourcing contact information.</p></div></div>
        <form className="stack-form" onSubmit={addSupplier}><label>Supplier name *<input required value={supplierForm.supplier_name} onChange={(e) => setSupplierForm({ ...supplierForm, supplier_name: e.target.value })} /></label>
          <label>Email<input type="email" value={supplierForm.email} onChange={(e) => setSupplierForm({ ...supplierForm, email: e.target.value })} /></label>
          <label>Phone<input value={supplierForm.phone_number} onChange={(e) => setSupplierForm({ ...supplierForm, phone_number: e.target.value })} /></label>
          <button className="primary">Add supplier</button></form>
        <div className="supplier-chips">{suppliers.map((s) => <span key={s.supplier_id}>{s.supplier_name}</span>)}</div>
      </section>
    </div>
  </>;
}

function Reports({ dashboard, workload, customers, parts, openRepair }) {
  const [query, setQuery] = useState("");
  const [matches, setMatches] = useState(customers);
  const [history, setHistory] = useState(null);
  const [repairQuery, setRepairQuery] = useState("");
  const [repairResults, setRepairResults] = useState([]);
  const lowStock = parts.filter((p) => p.quantity_in_stock <= 5);
  const s = dashboard?.completed_cost_stats || {};
  return <>
    <PageTitle eyebrow="Queries and analytics" title="Reports & search"
      description="Use live joins and aggregate queries to find histories, workloads, costs, and stock risks." />
    <div className="metrics-grid report-metrics">
      <Metric label="Completed repairs" value={s.completed_count || 0} tone="green" />
      <Metric label="Average total" value={money(s.avg_cost)} />
      <Metric label="Minimum total" value={money(s.min_cost)} tone="gray" />
      <Metric label="Maximum total" value={money(s.max_cost)} tone="purple" />
    </div>
    <div className="report-grid">
      <section className="panel"><div className="panel-heading"><div><h2>Customer repair history</h2><p>Search by name, email, or customer ID.</p></div></div>
        <form className="search-form" onSubmit={async (e) => { e.preventDefault(); setMatches(await api(`/customers?q=${encodeURIComponent(query)}`)); setHistory(null); }}>
          <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Try Jane Smith or 1" /><button className="primary">Search</button></form>
        <div className="search-results">{matches.map((c) => <button key={c.customer_id} onClick={async () => setHistory(await api(`/customers/${c.customer_id}/history`))}>
          <span><b>{c.first_name} {c.last_name}</b><small>{c.email || `Customer #${c.customer_id}`}</small></span><span>View</span></button>)}</div>
        {history && <div className="embedded-results"><h3>{history.customer.first_name} {history.customer.last_name}</h3>
          {history.history.filter((h) => h.repair_id).length ? history.history.filter((h) => h.repair_id).map((h) => <button key={h.repair_id} onClick={() => openRepair(h.repair_id)}>
            <span><b>Repair #{h.repair_id}</b><small>{h.brand} {h.model} - {h.problem_description}</small></span>
            <span className={statusClass(h.status)}>{h.status}</span></button>) : <Empty>No repair history.</Empty>}</div>}
      </section>
      <section className="panel"><div className="panel-heading"><div><h2>Repair search</h2><p>Search by ID, customer, device, or problem.</p></div></div>
        <form className="search-form" onSubmit={async (e) => { e.preventDefault(); setRepairResults(await api(`/repairs?q=${encodeURIComponent(repairQuery)}`)); }}>
          <input value={repairQuery} onChange={(e) => setRepairQuery(e.target.value)} placeholder="Try charging or MacBook" /><button className="primary">Search</button></form>
        <div className="embedded-results">{repairResults.map((r) => <button key={r.repair_id} onClick={() => openRepair(r.repair_id)}>
          <span><b>Repair #{r.repair_id} - {r.customer_name}</b><small>{r.device_name} - {r.problem_description}</small></span>
          <span className={statusClass(r.status)}>{r.status}</span></button>)}{repairQuery && !repairResults.length && <Empty>No matching repairs.</Empty>}</div>
      </section>
      <section className="panel span-2"><div className="panel-heading"><div><h2>Technician workload</h2><p>Active assignments and all recorded hours.</p></div></div>
        <TableWrap><table><thead><tr><th>Technician</th><th>Active repairs</th><th>Total recorded hours</th><th>Load</th></tr></thead>
          <tbody>{workload.map((w) => <tr key={w.technician_id}><td><b>{w.technician_name}</b></td><td>{w.active_repairs}</td><td>{Number(w.total_hours).toFixed(2)} h</td>
            <td><div className="load-bar"><span style={{ width: `${Math.min(100, Number(w.active_repairs) * 25)}%` }} /></div></td></tr>)}</tbody>
        </table></TableWrap>
      </section>
      <section className="panel span-2"><div className="panel-heading"><div><h2>Low-stock report</h2><p>Parts with five or fewer units on hand.</p></div><span className="count-badge">{lowStock.length}</span></div>
        {lowStock.length ? <TableWrap><table><thead><tr><th>Part</th><th>On hand</th><th>Unit cost</th><th>Inventory value</th></tr></thead>
          <tbody>{lowStock.map((p) => <tr key={p.part_id}><td><b>{p.part_name}</b></td><td><span className="stock low">{p.quantity_in_stock} units</span></td>
            <td>{money(p.unit_cost)}</td><td>{money(Number(p.unit_cost) * p.quantity_in_stock)}</td></tr>)}</tbody>
        </table></TableWrap> : <Empty>All parts are above the low-stock threshold.</Empty>}
      </section>
    </div>
  </>;
}
