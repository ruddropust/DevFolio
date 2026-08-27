import api from "./axios";

export const apiGet = async (path, params) => (await api.get(path, { params })).data;
export const apiPost = async (path, body) => (await api.post(path, body)).data;
export const apiPatch = async (path, body) => (await api.patch(path, body)).data;
export const apiDelete = async (path) => (await api.delete(path)).data;
