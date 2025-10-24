from flask import render_template, request, jsonify, current_app
from . import scanner_bp
from .services.acunetix_service import AcunetixService
import uuid

# Lưu trữ scan data
scans_db = {}


@scanner_bp.route('/')
def index():
    """Trang chính của scanner"""
    current_app.logger.info("Truy cập trang scanner")
    return render_template('scanner/index.html')


@scanner_bp.route('/api/profiles', methods=['GET'])
def get_profiles():
    """API lấy danh sách scanning profiles"""
    current_app.logger.info("Đang lấy danh sách profiles")
    
    service = AcunetixService()
    result = service.get_scanning_profiles()
    
    if result['success']:
        return jsonify({"profiles": result['profiles']})
    else:
        return jsonify({"error": result['error']}), 500


@scanner_bp.route('/api/scan', methods=['POST'])
def start_scan():
    """API khởi tạo scan mới"""
    data = request.json
    target_url = data.get('url')
    profile_id = data.get('profile_id', '11111111-1111-1111-1111-111111111111')
    
    if not target_url:
        return jsonify({"error": "URL không được cung cấp"}), 400
    
    custom_scan_id = str(uuid.uuid4()).replace('-', '')[:12]
    current_app.logger.info(f"Tạo scan ID: {custom_scan_id}")
    
    service = AcunetixService()
    
    # Tạo target
    target_result = service.create_target(target_url, f"Scan: {custom_scan_id}")
    if not target_result['success']:
        return jsonify({"error": target_result['error']}), 400
    
    target_id = target_result['target_id']
    
    # Khởi tạo scan
    scan_result = service.create_scan(target_id, profile_id)
    if not scan_result['success']:
        return jsonify({"error": scan_result['error']}), 400
    
    acunetix_scan_id = scan_result['scan_id']
    
    # Lưu vào database
    scans_db[custom_scan_id] = {
        "scan_id": custom_scan_id,
        "acunetix_scan_id": acunetix_scan_id,
        "target_url": target_url,
        "target_id": target_id,
        "profile_id": profile_id,
        "status": "processing",
        "progress": 0
    }
    
    current_app.logger.info(f"Scan created: {custom_scan_id}")
    
    return jsonify({
        "scan_id": custom_scan_id,
        "result_url": f"/scanner/result/{custom_scan_id}",
        "acunetix_scan_id": acunetix_scan_id
    })


@scanner_bp.route('/result/<scan_id>')
def result(scan_id):
    """Trang hiển thị kết quả scan"""
    if scan_id not in scans_db:
        return "Scan không tồn tại", 404
    return render_template('scanner/result.html', scan_id=scan_id)


@scanner_bp.route('/api/scans/<scan_id>/status')
def get_scan_status(scan_id):
    """API lấy trạng thái scan"""
    if scan_id not in scans_db:
        return jsonify({"error": "Scan không tồn tại"}), 404
    
    scan_info = scans_db[scan_id].copy()
    acunetix_scan_id = scan_info['acunetix_scan_id']
    
    service = AcunetixService()
    
    # Lấy thông tin scan cơ bản
    scan_data_result = service.get_scan_info(acunetix_scan_id)
    if scan_data_result['success']:
        scan_data = scan_data_result['data']
        current_session = scan_data.get('current_session', {})
        
        scan_info['status'] = current_session.get('status', scan_info['status'])
        scan_info['profile_name'] = scan_data.get('profile_name', 'Unknown')
        
        if 'severity_counts' in current_session:
            scan_info['severity_counts'] = current_session['severity_counts']
        else:
            scan_info['severity_counts'] = {"high": 0, "medium": 0, "low": 0, "info": 0}
    
    # Lấy result_id và statistics
    results_result = service.get_scan_results(acunetix_scan_id)
    if results_result['success']:
        result_id = results_result['result_id']
        
        stats_result = service.get_scan_statistics(acunetix_scan_id, result_id)
        if stats_result['success']:
            scan_info['progress'] = stats_result['progress']
            scan_info['status'] = stats_result['status']
            scan_info['locations'] = stats_result['locations']
            scan_info['request_count'] = stats_result['request_count']
            scan_info['avg_response_time'] = stats_result['avg_response_time']
    
    return jsonify(scan_info)
