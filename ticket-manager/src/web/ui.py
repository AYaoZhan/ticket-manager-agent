from flask import Blueprint, render_template, jsonify, request, current_app, redirect, url_for, abort

web_bp = Blueprint('web', __name__, template_folder='templates')


@web_bp.route('/tickets/new', methods=['GET'])
def new_ticket_form():
    return render_template('web/new_ticket.html')


@web_bp.route('/tickets/create', methods=['POST'])
def create_ticket_from_form():
    # Accept JSON payload from client-side JS or form-encoded data
    if request.is_json:
        json_data = request.get_json(silent=True)
        title = json_data.get('title') if json_data else None
        description = json_data.get('description') if json_data else None
    else:
        json_data = None
        title = request.form.get('title')
        description = request.form.get('description')
    # DEBUG
    print('DEBUG create_ticket_from_form: is_json=', request.is_json, 'json_data=', bool(json_data))

    if not title:
        return jsonify({'error': 'title is required'}), 400

    payload = {'title': title, 'description': description}

    # Call the app's REST API internally using the test client so we avoid external HTTP
    app = current_app._get_current_object()
    with app.test_client() as client:
        resp = client.post('/api/tickets/', json=payload)
        try:
            body = resp.get_json()
        except Exception:
            body = {'raw': resp.data.decode('utf-8')}

    # If this was a normal HTML form submission (non-JSON POST), render the success template
    # Rely on absence of JSON body to detect form submissions (avoids content-type mismatches)
    if json_data is None:
        if resp.status_code in (200, 201) and isinstance(body, dict):
            # Render the success page with the created ticket data
            return render_template('web/success.html', ticket=body)
        # fallback: show an error status
        abort(resp.status_code)

    # Otherwise return JSON (API-style call)
    return jsonify({'status': resp.status_code, 'body': body}), resp.status_code