import React, { useEffect, useRef, useState } from 'react';
import mermaid from 'mermaid';
import { Download, Check, Image as ImageIcon } from 'lucide-react';

mermaid.initialize({
  startOnLoad: false,
  theme: 'neutral',
  themeVariables: {
    darkMode: false,
    background: '#ffffff',
    primaryColor: '#f1f5f9',
    primaryTextColor: '#0f172a',
    primaryBorderColor: '#cbd5e1',
    lineColor: '#64748b',
    secondaryColor: '#f8fafc',
    tertiaryColor: '#ffffff',
    fontFamily: 'Inter, system-ui, sans-serif',
  },
  er: {
    useMaxWidth: true,
  },
});

export default function MermaidViewer({ chart, title = 'Database ERD Diagram' }) {
  const containerRef = useRef(null);
  const [downloadingPng, setDownloadingPng] = useState(false);
  const [downloadingSvg, setDownloadingSvg] = useState(false);

  useEffect(() => {
    if (chart && containerRef.current) {
      const renderId = `mermaid-${Math.random().toString(36).substr(2, 9)}`;
      try {
        mermaid.render(renderId, chart).then(({ svg }) => {
          if (containerRef.current) {
            containerRef.current.innerHTML = svg;
          }
        }).catch((err) => {
          console.error('Mermaid render error:', err);
          if (containerRef.current) {
            containerRef.current.innerHTML = `<pre class="text-xs text-slate-500 p-4 font-mono">${chart}</pre>`;
          }
        });
      } catch (err) {
        if (containerRef.current) {
          containerRef.current.innerHTML = `<pre class="text-xs text-slate-500 p-4 font-mono">${chart}</pre>`;
        }
      }
    }
  }, [chart]);

  const handleDownloadSvg = () => {
    if (!containerRef.current) return;
    const svgEl = containerRef.current.querySelector('svg');
    if (!svgEl) return;

    setDownloadingSvg(true);
    try {
      const serializer = new XMLSerializer();
      let source = serializer.serializeToString(svgEl);
      if (!source.match(/^<svg[^>]+xmlns="http\:\/\/www\.w3\.org\/2000\/svg"/)) {
        source = source.replace(/^<svg/, '<svg xmlns="http://www.w3.org/2000/svg"');
      }
      const blob = new Blob([source], { type: 'image/svg+xml;charset=utf-8' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `erd_diagram_${Date.now()}.svg`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    } catch (e) {
      console.error('Failed to download SVG:', e);
    } finally {
      setTimeout(() => setDownloadingSvg(false), 1000);
    }
  };

  const handleDownloadPng = () => {
    if (!containerRef.current) return;
    const svgEl = containerRef.current.querySelector('svg');
    if (!svgEl) return;

    setDownloadingPng(true);
    try {
      const serializer = new XMLSerializer();
      let source = serializer.serializeToString(svgEl);
      if (!source.match(/^<svg[^>]+xmlns="http\:\/\/www\.w3\.org\/2000\/svg"/)) {
        source = source.replace(/^<svg/, '<svg xmlns="http://www.w3.org/2000/svg"');
      }

      const svgBlob = new Blob([source], { type: 'image/svg+xml;charset=utf-8' });
      const url = URL.createObjectURL(svgBlob);
      const img = new Image();

      img.onload = () => {
        const bbox = svgEl.getBoundingClientRect();
        const scale = 2;
        const width = Math.max(bbox.width * scale, 1200);
        const height = Math.max(bbox.height * scale, 800);

        const canvas = document.createElement('canvas');
        canvas.width = width;
        canvas.height = height;
        const ctx = canvas.getContext('2d');

        // Clean white executive canvas background
        ctx.fillStyle = '#ffffff';
        ctx.fillRect(0, 0, width, height);

        const drawWidth = width * 0.92;
        const drawHeight = (img.height / img.width) * drawWidth;
        const offsetX = (width - drawWidth) / 2;
        const offsetY = Math.max((height - drawHeight) / 2, 20);

        ctx.drawImage(img, offsetX, offsetY, drawWidth, drawHeight);
        URL.revokeObjectURL(url);

        const pngUrl = canvas.toDataURL('image/png');
        const a = document.createElement('a');
        a.href = pngUrl;
        a.download = `erd_diagram_${Date.now()}.png`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        setDownloadingPng(false);
      };

      img.onerror = () => {
        URL.revokeObjectURL(url);
        setDownloadingPng(false);
        handleDownloadSvg();
      };

      img.src = url;
    } catch (e) {
      console.error('Failed to download PNG:', e);
      setDownloadingPng(false);
    }
  };

  return (
    <div className="w-full rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-sm overflow-hidden">
      {/* Diagram Action Bar */}
      <div className="flex flex-wrap items-center justify-between px-5 py-3 border-b border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950 gap-3">
        <div className="flex items-center space-x-2 text-xs font-semibold text-slate-700 dark:text-slate-300">
          <ImageIcon className="h-4 w-4 text-blue-600 dark:text-blue-400" />
          <span>{title}</span>
        </div>

        <div className="flex items-center space-x-2">
          <button
            type="button"
            id="btn-download-erd-svg"
            onClick={handleDownloadSvg}
            disabled={downloadingSvg}
            className="btn-secondary px-3 py-1.5 rounded-lg text-xs font-medium flex items-center space-x-1.5"
            title="Download vector graphic (.svg)"
          >
            {downloadingSvg ? (
              <Check className="h-3.5 w-3.5 text-emerald-600" />
            ) : (
              <Download className="h-3.5 w-3.5 text-slate-500" />
            )}
            <span>Export SVG</span>
          </button>

          <button
            type="button"
            id="btn-download-erd-png"
            onClick={handleDownloadPng}
            disabled={downloadingPng}
            className="btn-primary px-3 py-1.5 rounded-lg text-xs font-medium flex items-center space-x-1.5"
            title="Export high-resolution image (.png)"
          >
            {downloadingPng ? (
              <Check className="h-3.5 w-3.5 text-white" />
            ) : (
              <Download className="h-3.5 w-3.5 text-white" />
            )}
            <span>Export PNG</span>
          </button>
        </div>
      </div>

      {/* Rendered Container */}
      <div className="w-full overflow-x-auto p-6 flex items-center justify-center min-h-[340px] bg-white dark:bg-slate-950">
        <div ref={containerRef} className="w-full flex justify-center [&_svg]:max-w-full" />
      </div>
    </div>
  );
}
