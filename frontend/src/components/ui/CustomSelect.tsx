import React, { useState, useRef, useEffect } from 'react';
import { ChevronDown } from 'lucide-react';

interface Option {
  value: string;
  label: string;
}

interface CustomSelectProps {
  value: string;
  onChange: (val: string) => void;
  options: Option[];
  placeholder?: string;
  className?: string;
  buttonClassName?: string;
  icon?: React.ReactNode;
}

import { useTranslation } from 'react-i18next';

export function CustomSelect({ value, onChange, options, placeholder, className = "", buttonClassName, icon }: CustomSelectProps) {
  const { t } = useTranslation();
  const effectivePlaceholder = placeholder || t("ui.common.select");
  const [isOpen, setIsOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) {
        setIsOpen(false);
      }
    };
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  const selectedOption = options.find(o => o.value === value);

  return (
    <div className={`relative ${className}`} ref={ref}>
      <button
        type="button"
        onClick={() => setIsOpen(!isOpen)}
        className={`w-full flex items-center justify-between border border-neutral-800 rounded-xl text-sm text-neutral-200 focus:outline-none focus:ring-2 focus:ring-emerald-500/50 transition-all hover:bg-neutral-800/80 gap-2 ${buttonClassName || 'bg-neutral-900/50 backdrop-blur-md px-4 py-2'}`}
      >
        <div className="flex items-center gap-2 truncate">
          {icon && <span className="text-neutral-400 flex-shrink-0">{icon}</span>}
          <span className="truncate">{selectedOption ? selectedOption.label : effectivePlaceholder}</span>
        </div>
        <ChevronDown className={`w-4 h-4 text-neutral-400 transition-transform flex-shrink-0 ${isOpen ? 'rotate-180' : ''}`} />
      </button>

      {isOpen && (
        <div className="absolute z-50 w-full mt-2 bg-neutral-900/95 backdrop-blur-xl border border-neutral-800 rounded-xl shadow-2xl overflow-hidden animate-in fade-in zoom-in-95 duration-200 origin-top">
          <div className="max-h-60 overflow-y-auto py-1">
            {options.map((opt) => (
              <button
                key={opt.value}
                type="button"
                onClick={() => {
                  onChange(opt.value);
                  setIsOpen(false);
                }}
                className={`w-full flex text-left px-4 py-2.5 text-sm transition-colors hover:bg-neutral-800/80 ${
                  value === opt.value ? 'bg-emerald-500/10 text-emerald-400 font-semibold' : 'text-neutral-300'
                }`}
              >
                {opt.label}
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
