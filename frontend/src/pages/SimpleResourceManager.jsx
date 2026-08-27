import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Plus, Trash2 } from "lucide-react";
import api from "../api/axios";
import { EmptyState, LoadingGrid } from "../components/ui/States";

const get = async (path, params) => (await api.get(path, { params })).data;
const results = (data) => Array.isArray(data) ? data : (data?.results || []);

export default function SimpleResourceManager({ resource, label, fields, columns }) {
  const client = useQueryClient();
  const [open, setOpen] = useState(false);
  const [confirmId, setConfirmId] = useState(null);
  const initial = Object.fromEntries(fields.map((field) => [field.name, field.default ?? ""]));
  const [form, setForm] = useState(initial);
  const query = useQuery({ queryKey: ["dashboard-resource", resource], queryFn: () => get(`/${resource}/`, { page_size: 50 }) });
  const create = useMutation({ mutationFn: (body) => api.post(`/${resource}/`, body), onSuccess: () => { client.invalidateQueries({ queryKey: ["dashboard-resource", resource] }); setForm(initial); setOpen(false); } });
  const remove = useMutation({ mutationFn: (id) => api.delete(`/${resource}/${id}/`), onSuccess: () => { client.invalidateQueries({ queryKey: ["dashboard-resource", resource] }); setConfirmId(null); } });
  if (query.isLoading) return <LoadingGrid count={2} />;
  const items = results(query.data);
  return <><div className="section-heading"><div><div className="eyebrow">Owner content</div><h1>{label}</h1></div><button className="button button-primary" onClick={() => setOpen((value) => !value)}><Plus size={16} /> Add {label.toLowerCase()}</button></div>{open && <form className="card card-body form" style={{ marginBottom: 24 }} onSubmit={(event) => { event.preventDefault(); create.mutate(form); }}>{fields.map((field) => <div className="field" key={field.name}><label htmlFor={`${resource}-${field.name}`}>{field.label}</label>{field.type === "textarea" ? <textarea id={`${resource}-${field.name}`} className="textarea" value={form[field.name]} onChange={(e) => setForm({ ...form, [field.name]: e.target.value })} required={field.required} /> : field.type === "select" ? <select id={`${resource}-${field.name}`} className="select" value={form[field.name]} onChange={(e) => setForm({ ...form, [field.name]: e.target.value })} required={field.required}><option value="">Choose {field.label.toLowerCase()}</option>{field.options.map(([value, optionLabel]) => <option key={value} value={value}>{optionLabel}</option>)}</select> : <input id={`${resource}-${field.name}`} type={field.type || "text"} className="input" value={form[field.name]} onChange={(e) => setForm({ ...form, [field.name]: e.target.value })} required={field.required} />}</div>)}{create.isError && <div className="error">Could not save this item. Please check the fields.</div>}<button className="button button-primary" disabled={create.isPending}>{create.isPending ? "Saving…" : "Save"}</button></form>}{items.length ? <div className="table-wrap"><table><thead><tr>{columns.map(([key, heading]) => <th key={key}>{heading}</th>)}<th>Actions</th></tr></thead><tbody>{items.map((item) => <tr key={item.id}>{columns.map(([key]) => <td key={key}>{item[key] ?? "—"}</td>)}<td><button className="icon-button" title={`Delete ${label.toLowerCase()}`} onClick={() => setConfirmId(item.id)}><Trash2 size={16} /></button></td></tr>)}</tbody></table></div> : <EmptyState message={`No ${label.toLowerCase()} yet.`} />}{confirmId && <div role="dialog" aria-modal="true" className="card card-body" style={{ position: "fixed", inset: "50% auto auto 50%", transform: "translate(-50%, -50%)", zIndex: 30, width: "min(420px, calc(100% - 32px))", boxShadow: "var(--shadow-md)" }}><h3>Delete this {label.toLowerCase().replace(/s$/, "")}?</h3><p>This action cannot be undone.</p><div className="button-row"><button className="button button-danger" onClick={() => remove.mutate(confirmId)}>Delete</button><button className="button button-secondary" onClick={() => setConfirmId(null)}>Cancel</button></div></div>}</>;
}
