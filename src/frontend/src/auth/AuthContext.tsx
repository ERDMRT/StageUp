import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
  type ReactNode,
} from "react";
import { fetchCurrentUser, loginUser, registerUser } from "../api/auth";
import { ApiError, getStoredToken, onUnauthorized, setStoredToken } from "../api/client";
import type { LoginInput, RegisterInput, User } from "../types/api";

interface AuthContextValue {
  user: User | null;
  token: string | null;
  loading: boolean;
  sessionError: string | null;
  login: (input: LoginInput) => Promise<void>;
  register: (input: RegisterInput) => Promise<void>;
  logout: () => void;
  retrySession: () => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(() => getStoredToken());
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState<boolean>(() => Boolean(getStoredToken()));
  const [sessionError, setSessionError] = useState<string | null>(null);
  const [retryCount, setRetryCount] = useState(0);

  // login() içinde /api/auth/me zaten doğrulandıysa token state güncellemesi sonrası
  // useEffect'in aynı isteği ikinci kez atmasını engeller.
  const verifiedTokenRef = useRef<string | null>(null);

  const logout = useCallback(() => {
    verifiedTokenRef.current = null;
    setStoredToken(null);
    setToken(null);
    setUser(null);
    setSessionError(null);
    setLoading(false);
  }, []);

  const retrySession = useCallback(() => {
    verifiedTokenRef.current = null;
    setSessionError(null);
    setRetryCount((count) => count + 1);
  }, []);

  useEffect(() => {
    return onUnauthorized(() => {
      verifiedTokenRef.current = null;
      setToken(null);
      setUser(null);
      setSessionError(null);
      setLoading(false);
    });
  }, []);

  useEffect(() => {
    if (!token) {
      setLoading(false);
      setSessionError(null);
      return;
    }

    if (verifiedTokenRef.current === token) {
      setLoading(false);
      setSessionError(null);
      return;
    }

    let cancelled = false;
    setLoading(true);
    setSessionError(null);

    fetchCurrentUser()
      .then((currentUser) => {
        if (!cancelled) {
          verifiedTokenRef.current = token;
          setUser(currentUser);
        }
      })
      .catch((err) => {
        if (cancelled) return;
        // 401 durumunda apiRequest onUnauthorized dinleyicisi oturumu zaten temizler.
        // 500 veya bağlantı hatalarında token korunur ve kullanıcıya tekrar deneme sunulur.
        if (err instanceof ApiError && err.status === 401) {
          logout();
          return;
        }
        const message =
          err instanceof ApiError
            ? err.message
            : "Oturum bilgileri alınamadı. Lütfen tekrar deneyin.";
        setSessionError(message);
      })
      .finally(() => {
        if (!cancelled) {
          setLoading(false);
        }
      });

    return () => {
      cancelled = true;
    };
  }, [token, retryCount, logout]);

  const login = useCallback(async (input: LoginInput) => {
    const tokenResponse = await loginUser(input);
    setStoredToken(tokenResponse.access_token);
    // Token'ı doğrulamadan önce ref'e yazarak useEffect'in mükerrer /me çağrısını önle.
    verifiedTokenRef.current = tokenResponse.access_token;
    try {
      const currentUser = await fetchCurrentUser();
      setSessionError(null);
      setToken(tokenResponse.access_token);
      setUser(currentUser);
    } catch (err) {
      verifiedTokenRef.current = null;
      if (err instanceof ApiError && err.status === 401) {
        setStoredToken(null);
        setToken(null);
        setUser(null);
      }
      throw err;
    }
  }, []);

  const register = useCallback(
    async (input: RegisterInput) => {
      await registerUser(input);
      await login({ email: input.email, password: input.password });
    },
    [login],
  );

  const value = useMemo(
    () => ({
      user,
      token,
      loading,
      sessionError,
      login,
      register,
      logout,
      retrySession,
    }),
    [user, token, loading, sessionError, login, register, logout, retrySession],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

// eslint-disable-next-line react-refresh/only-export-components
export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth yalnızca AuthProvider içinde kullanılabilir.");
  }
  return ctx;
}
