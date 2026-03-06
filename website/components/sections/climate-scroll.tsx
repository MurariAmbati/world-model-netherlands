'use client';

import { useEffect } from 'react';
import ScrollExpandMedia from '@/components/ui/scroll-expansion-hero';

const ClimateContent = () => {
  return (
    <div className='max-w-4xl mx-auto'>
      <h2 className='text-3xl font-bold mb-6 text-black dark:text-white'>
        Explore Climate Scenarios
      </h2>
      <p className='text-lg mb-8 text-gray-700 dark:text-gray-300'>
        The Netherlands Climate World Model integrates KNMI&apos;23 climate scenarios
        to project future conditions across water systems, land use, energy infrastructure,
        and urban environments. Explore how different adaptation strategies perform under
        varying climate futures.
      </p>
      <p className='text-lg mb-8 text-gray-700 dark:text-gray-300'>
        Our integrated approach connects atmospheric modeling with socio-economic factors,
        enabling comprehensive policy analysis for sustainable development in the Netherlands.
      </p>
    </div>
  );
};

export function ClimateScrollExpansion() {
  useEffect(() => {
    const resetEvent = new Event('resetSection');
    window.dispatchEvent(resetEvent);
  }, []);

  return (
    <div className='min-h-screen bg-white dark:bg-black'>
      <ScrollExpandMedia
        mediaType='image'
        mediaSrc='https://images.unsplash.com/photo-1506905925346-21bda4d32df4?q=80&w=1280&auto=format&fit=crop'
        bgImageSrc='https://images.unsplash.com/photo-1534088568595-a066f410bcda?q=80&w=1920&auto=format&fit=crop'
        title='Climate Scenarios'
        date='KNMI 2023'
        scrollToExpand='Scroll to Explore'
        textBlend
      >
        <ClimateContent />
      </ScrollExpandMedia>
    </div>
  );
}

export default ClimateScrollExpansion;
