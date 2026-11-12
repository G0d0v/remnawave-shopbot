"""Admin editor routes, served by the existing authenticated Flask application."""

from flask import jsonify, request, render_template, Response, send_from_directory
from . import store
from .rendering import ROOT, render_webapp, preview_data, ASSET_VERSION
from .schema import PRESETS, BLOCKS, ICON_PATHS, ICON_SLOTS
from markupsafe import Markup
import mimetypes

def register_design_routes(app,login_required,common):
    @app.context_processor
    def visual_design_context():
        def svg(name):
            path=ICON_PATHS.get(name,ICON_PATHS['settings'])
            return Markup('<svg class="sb-icon" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+path+'"/></svg>')
        return {"design_icon_library": ICON_PATHS, "design_asset_version": ASSET_VERSION,"design_svg":svg}

    @app.get('/design-static/<path:filename>')
    def design_static(filename):
        max_age=31536000 if request.args.get('v')==ASSET_VERSION else 3600
        compressed=(ROOT/'static'/(filename+'.gz')).resolve()
        if request.accept_encodings['gzip']>0 and compressed.is_relative_to((ROOT/'static').resolve()) and compressed.is_file():
            response=send_from_directory(ROOT/'static',filename+'.gz',max_age=max_age)
            response.headers['Content-Encoding']='gzip'
            response.headers['Content-Type']=mimetypes.guess_type(filename)[0] or 'application/octet-stream'
        else: response=send_from_directory(ROOT/'static',filename,max_age=max_age)
        response.vary.add('Accept-Encoding')
        return response

    @app.get('/design-assets/<identity>')
    def design_asset(identity):
        asset=store.get_asset(identity)
        if not asset: return Response(status=404)
        return Response(asset[1],mimetype=asset[0],headers={'Cache-Control':'public, max-age=31536000, immutable','X-Content-Type-Options':'nosniff'})

    @app.get('/webapp-design')
    @login_required
    def design_editor():
        return render_template('webapp_design.html',design_document=store.get_document(),design_presets=PRESETS,design_blocks=BLOCKS,design_icons=ICON_PATHS,design_slots=ICON_SLOTS,design_version=ASSET_VERSION,**common())

    @app.route('/webapp-design/document',methods=['GET','POST'])
    @login_required
    def design_document():
        if request.method=='GET': return jsonify(ok=True,document=store.get_document())
        payload=request.get_json(silent=True)
        if not isinstance(payload,dict): return jsonify(ok=False,error='Ожидается JSON-объект'),400
        try:
            if payload.get('action') not in {'draft','publish','restore'}: raise ValueError('Неизвестное действие')
            if payload['action']=='restore':
                document=store.restore_revision(payload.get('history_id'),payload.get('revision'))
            else:
                document=store.save_document(payload.get('config'),payload.get('revision'),publish=payload['action']=='publish',runtime=payload.get('runtime'))
            return jsonify(ok=True,document=document)
        except store.ConflictError as exc: return jsonify(ok=False,error=str(exc)),409
        except (ValueError,TypeError,KeyError) as exc: return jsonify(ok=False,error=str(exc)),422

    @app.get('/webapp-design/preview')
    @login_required
    def design_preview():
        return Response(render_webapp(store.get_document()['draft'],preview_data(),preview=True),mimetype='text/html',headers={'Cache-Control':'no-store'})

    @app.post('/webapp-design/assets')
    @login_required
    def design_upload():
        file=request.files.get('file')
        if not file: return jsonify(ok=False,error='Выберите изображение'),400
        try: return jsonify(ok=True,url=store.save_asset(file.stream.read(5*1024*1024+1)))
        except ValueError as exc: return jsonify(ok=False,error=str(exc)),422

    @app.post('/webapp-design/export')
    @login_required
    def design_export():
        try:
            payload=request.get_json(silent=True) or {}
            if not isinstance(payload,dict): raise ValueError('Ожидается JSON-объект')
            return Response(store.encode(store.export_bundle(payload.get('config'))),mimetype='application/json',headers={'Content-Disposition':'attachment; filename="shopbot-design.json"','Cache-Control':'no-store'})
        except (ValueError,TypeError) as exc: return jsonify(ok=False,error=str(exc)),422

    @app.post('/webapp-design/import')
    @login_required
    def design_import():
        if request.content_length and request.content_length>48*1024*1024: return jsonify(ok=False,error='Файл слишком большой'),413
        payload=request.get_json(silent=True) or {}
        if not isinstance(payload,dict): return jsonify(ok=False,error='Ожидается JSON-объект'),400
        try: return jsonify(ok=True,document=store.import_bundle(payload.get('bundle'),payload.get('revision')))
        except store.ConflictError as exc: return jsonify(ok=False,error=str(exc)),409
        except (ValueError,TypeError,KeyError) as exc: return jsonify(ok=False,error=str(exc)),422
