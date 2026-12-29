interface LocationStateWithFrom {
  from?: {
    pathname?: string;
    search?: string;
  };
}

/**
 * Yalnızca uygulama içi güvenli göreli yollara yönlendirir (`/` ile başlayıp `//` ile başlamayan).
 */
export function resolveRedirectTarget(state: unknown): string {
  if (!state || typeof state !== "object") {
    return "/";
  }
  const from = (state as LocationStateWithFrom).from;
  if (!from || typeof from.pathname !== "string") {
    return "/";
  }
  const pathname = from.pathname;
  if (!pathname.startsWith("/") || pathname.startsWith("//")) {
    return "/";
  }
  if (pathname === "/login" || pathname === "/register") {
    return "/";
  }
  const search = typeof from.search === "string" && from.search.startsWith("?") ? from.search : "";
  return `${pathname}${search}`;
}
