import { useTranslation } from 'react-i18next';
import { Globe } from 'lucide-react';
import { CustomSelect } from './ui/CustomSelect';

export function LanguageSelector() {
  const { i18n, t } = useTranslation();

  const handleLanguageChange = (val: string) => {
    i18n.changeLanguage(val);
  };

  const options = [
    { value: 'en', label: `🇬🇧 ${t('ui.en')}` },
    { value: 'it', label: `🇮🇹 ${t('ui.it')}` },
  ];

  return (
    <div className="w-40">
      <CustomSelect
        value={i18n.resolvedLanguage || 'en'}
        onChange={handleLanguageChange}
        options={options}
        icon={<Globe className="w-4 h-4" />}
      />
    </div>
  );
}
