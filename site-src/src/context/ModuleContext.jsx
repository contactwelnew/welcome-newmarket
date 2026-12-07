import React, { createContext, useContext, useEffect, useState } from 'react';
import { supabase } from '../supabaseClient';
import { DEFAULT_MODULE_STATE, isModuleEnabled, isPathEnabled } from '../config/modules';

const CACHE_KEY = 'wg_site_modules_v1';

const ModuleContext = createContext({
  modules: DEFAULT_MODULE_STATE,
  moduleConfigs: {},
  loading: false,
  isAdminPreview: false,
  // Outside ModuleProvider (e.g., isolated component unit tests), keep modules visible.
  isModuleEnabled: () => true,
  isPathEnabled: () => true,
  refreshModules: async () => {},
});

function readCachedModules() {
  try {
    const raw = localStorage.getItem(CACHE_KEY);
    if (!raw) return null;
    const parsed = JSON.parse(raw);
    if (parsed && typeof parsed === 'object') {
      return { ...DEFAULT_MODULE_STATE, ...parsed };
    }
  } catch (_) {}
  return null;
}

export function ModuleProvider({ children }) {
  const [modules, setModules] = useState(() => readCachedModules() || DEFAULT_MODULE_STATE);
  const [moduleConfigs, setModuleConfigs] = useState({});
  const [loading, setLoading] = useState(true);
  const [isAdminPreview, setIsAdminPreview] = useState(false);

  const loadModules = async () => {
    try {
      const { data, error } = await supabase
        .from('site_modules')
        .select('module_key, enabled, config');

      if (!error && Array.isArray(data) && data.length > 0) {
        const nextState = { ...DEFAULT_MODULE_STATE };
        const nextConfigs = {};
        for (const row of data) {
          if (row.module_key) {
            nextState[row.module_key] = Boolean(row.enabled);
            if (row.config) nextConfigs[row.module_key] = row.config;
          }
        }
        setModules(nextState);
        setModuleConfigs(nextConfigs);
        try {
          localStorage.setItem(CACHE_KEY, JSON.stringify(nextState));
        } catch (_) {}
      }
    } catch (_) {
      // Keep fallback/cached state if table is not yet initialized
    } finally {
      setLoading(false);
    }
  };

  const checkAdminSession = async () => {
    try {
      const { data: { session } } = await supabase.auth.getSession();
      if (!session?.user) {
        setIsAdminPreview(false);
        return;
      }
      const { data: profile } = await supabase
        .from('user_profiles')
        .select('role')
        .eq('id', session.user.id)
        .maybeSingle();

      const role = String(profile?.role || '').toLowerCase().trim();
      const allowed = ['super_admin', 'second_admin', 'admin', 'content_admin', 'viewer'];
      setIsAdminPreview(allowed.includes(role));
    } catch (_) {
      setIsAdminPreview(false);
    }
  };

  useEffect(() => {
    loadModules();
    checkAdminSession();

    const { data: authSub } = supabase.auth.onAuthStateChange(() => {
      checkAdminSession();
    });

    return () => {
      authSub?.subscription?.unsubscribe();
    };
  }, []);

  const value = {
    modules,
    moduleConfigs,
    loading,
    isAdminPreview,
    isModuleEnabled: (key) => isModuleEnabled(modules, key),
    isPathEnabled: (path) => isPathEnabled(modules, path),
    refreshModules: loadModules,
  };

  return <ModuleContext.Provider value={value}>{children}</ModuleContext.Provider>;
}

export function useModules() {
  return useContext(ModuleContext);
}
