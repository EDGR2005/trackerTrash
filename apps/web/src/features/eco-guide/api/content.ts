import type { Category, DropOffPoint, TipsResponse, TipTopic } from "@contracts";
import { api } from "@/shared/api-client";

export const getGuide = () => api<Category[]>("/public/content/guide", { auth: false });

export const getTips = (topic: TipTopic | "all") =>
  api<TipsResponse>(`/public/content/tips${topic === "all" ? "" : `?topic=${topic}`}`, { auth: false });

export const getDropOffPoints = () => api<DropOffPoint[]>("/public/content/drop-off-points", { auth: false });
